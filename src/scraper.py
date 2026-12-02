import math
import time
import random
from curl_cffi import requests
from datetime import datetime, timedelta

from src.config import (
    BUSCAR_MES_TODO, BUSCAR_ULTIMOS_7_DIAS, BUSCAR_APENAS_HOJE,
    TAMANHO_LOTE, TIMEOUT_LISTAGEM, TIMEOUT_DETALHE,
    MAX_TENTATIVAS, PAUSA_RETRY_BASE,
    ESTADOS_ALVO, LISTA_USER_AGENTS,
    NEGATIVE_KEYWORDS, POSITIVE_KEYWORDS
)

URL_LISTAGEM_PNCP = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
TOTAL_UFS_BRASIL = 27


def _requisitar_pagina(session, params, contexto_log):
    """
    Executa a requisição paginada na API do PNCP com timeout estendido,
    tratamento de HTTP 204 (sem registros), backoff exponencial e renovação
    de sessão em caso de falha de rede/timeout.

    Retorna (status, dados_json, session):
      - status == "ok": dados_json contém o JSON da página
      - status == "vazio": API retornou 204 (sem registros)
      - status == "erro": todas as tentativas falharam
    """
    ultimo_erro = "erro desconhecido"

    for tentativa in range(1, MAX_TENTATIVAS + 1):
        session.headers.update({'User-Agent': random.choice(LISTA_USER_AGENTS)})
        try:
            response = session.get(
                URL_LISTAGEM_PNCP,
                params=params,
                timeout=TIMEOUT_LISTAGEM,
                impersonate="chrome",
                verify=False
            )

            # A API do PNCP retorna HTTP 204 quando não há registros para o filtro/página.
            if response.status_code == 204:
                return "vazio", {}, session

            if response.status_code in (429, 500, 502, 503, 504):
                ultimo_erro = f"HTTP {response.status_code}"
            else:
                response.raise_for_status()
                return "ok", response.json(), session

        except Exception as exc:
            ultimo_erro = type(exc).__name__
            # Renova a sessão para evitar reutilizar conexão presa após timeout/reset.
            try:
                session.close()
            except Exception:
                pass
            session = requests.Session()

        if tentativa < MAX_TENTATIVAS:
            espera = min(PAUSA_RETRY_BASE * (2 ** (tentativa - 1)), 45) + random.uniform(0.5, 2.0)
            print(
                f"  [!] {contexto_log} falhou ({ultimo_erro}). "
                f"Tentativa {tentativa}/{MAX_TENTATIVAS} - aguardando {espera:.0f}s..."
            )
            time.sleep(espera)

    print(f"  [X] {contexto_log} falhou apos {MAX_TENTATIVAS} tentativas ({ultimo_erro}). Guardada para reprocessamento.")
    return "erro", None, session


def _processar_licitacoes(licitacoes_da_pagina, session, hoje, licitacoes_filtradas, vistos):
    """Aplica filtro raso, deep fetch, filtro positivo e validação de prazo."""
    for licitacao in licitacoes_da_pagina:
        num_controle = licitacao.get('numeroControlePNCP')
        if num_controle and num_controle in vistos:
            continue

        objeto_resumo = licitacao.get('objetoCompra', '') or ''
        informacao_complementar = licitacao.get('informacaoComplementar', '') or ''
        texto_completo_busca = f"{objeto_resumo} {informacao_complementar}".lower()

        if any(negativa in texto_completo_busca for negativa in NEGATIVE_KEYWORDS):
            continue

        cnpj_orgao = licitacao.get('orgaoEntidade', {}).get('cnpj', '')
        ano_compra = licitacao.get('anoCompra', '')
        seq_compra = licitacao.get('sequencialCompra', '')
        link_oficial_pncp = f"https://pncp.gov.br/app/editais/{cnpj_orgao}/{ano_compra}/{seq_compra}"

        texto_profundo = texto_completo_busca
        objeto_final_salvar = objeto_resumo

        try:
            url_detalhe = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj_orgao}/compras/{ano_compra}/{seq_compra}"
            time.sleep(random.uniform(0.1, 0.3))
            res_detalhe = session.get(
                url_detalhe,
                timeout=TIMEOUT_DETALHE,
                impersonate="chrome",
                verify=False
            )

            if res_detalhe.status_code == 200:
                dados_detalhe = res_detalhe.json()
                if dados_detalhe.get('objetoCompra'):
                    objeto_final_salvar = dados_detalhe.get('objetoCompra')
                info_longa = dados_detalhe.get('informacaoComplementar', '') or ''
                texto_profundo = f"{texto_profundo} {objeto_final_salvar} {info_longa}".lower()
        except Exception:
            pass

        palavras_found = [pos for pos in POSITIVE_KEYWORDS if pos in texto_profundo]

        if not palavras_found:
            continue

        data_fim_envio = licitacao.get('dataEncerramentoProposta', None)
        status_propostas = "Nao informado"

        if data_fim_envio:
            try:
                data_fim_dt = datetime.strptime(data_fim_envio[:19], '%Y-%m-%dT%H:%M:%S')
                if hoje < data_fim_dt:
                    status_propostas = "Aberta (Recebendo Propostas)"
                else:
                    status_propostas = "Encerrada / Prazo Esgotado"
            except Exception:
                status_propostas = "Erro ao calcular prazo"

        if status_propostas == "Encerrada / Prazo Esgotado":
            continue

        palavras_string = ", ".join([p.strip() for p in palavras_found])

        dados_limpos = {
            "Prioridade": "ALTA",
            "Status Propostas": status_propostas,
            "Prazo Limite Envio": data_fim_envio[:10] if data_fim_envio else "N/A",
            "UF": licitacao.get('unidadeOrgao', {}).get('ufSigla', 'N/A'),
            "Órgão": licitacao.get('orgaoEntidade', {}).get('razaoSocial', 'N/A'),
            "CNPJ do Órgão": cnpj_orgao,
            "Unidade Compradora": licitacao.get('unidadeOrgao', {}).get('nomeUnidade', 'N/A'),
            "Modalidade": licitacao.get('modalidadeNome', 'Pregão'),
            "Número do Processo": num_controle or 'N/A',
            "Valor Estimado (R$)": licitacao.get('valorTotalEstimado', 0.0),
            "Palavras-Chave Encontradas": palavras_string,
            "Objeto da Compra": objeto_final_salvar,
            "Link PNCP": link_oficial_pncp
        }
        licitacoes_filtradas.append(dados_limpos)
        if num_controle:
            vistos.add(num_controle)


def buscar_licitacoes_filtradas():
    hoje = datetime.now()
    inicio_do_mes = hoje.replace(day=1)
    dias_para_buscar = []

    if BUSCAR_MES_TODO:
        dia_corrente = inicio_do_mes
        while dia_corrente <= hoje:
            if dia_corrente.weekday() < 5:
                dias_para_buscar.append(dia_corrente.strftime('%Y%m%d'))
            dia_corrente += timedelta(days=1)
        print(f"Iniciando varredura MENSAL (Dias Uteis) de {inicio_do_mes.strftime('%d/%m/%Y')} ate {hoje.strftime('%d/%m/%Y')}...")

    elif BUSCAR_ULTIMOS_7_DIAS:
        for i in range(7):
            dia_alvo = hoje - timedelta(days=i)
            if dia_alvo.weekday() < 5:
                dias_para_buscar.append(dia_alvo.strftime('%Y%m%d'))
        dias_para_buscar.reverse()
        print("Iniciando varredura dos ULTIMOS 7 DIAS UTEIS...")

    elif BUSCAR_APENAS_HOJE:
        if hoje.weekday() < 5:
            dias_para_buscar.append(hoje.strftime('%Y%m%d'))
            print(f"Iniciando varredura EXCLUSIVA para o dia atual ({hoje.strftime('%d/%m/%Y')})...")
        else:
            data_sexta_feira = hoje - timedelta(days=hoje.weekday() - 4)
            dias_para_buscar.append(data_sexta_feira.strftime('%Y%m%d'))
            print(f"Fim de semana detectado. Iniciando varredura para a ultima sexta-feira util ({data_sexta_feira.strftime('%d/%m/%Y')})...")

    # Quando todos os 27 estados estão selecionados, consultar o Brasil inteiro sem filtro de UF
    # reduz drasticamente o número de chamadas à API e evita dezenas de esperas em estados pequenos.
    ufs_unicas = {uf.strip().upper() for uf in ESTADOS_ALVO if uf.strip()}
    modo_brasil_inteiro = len(ufs_unicas) >= TOTAL_UFS_BRASIL
    alvos = [None] if modo_brasil_inteiro else ESTADOS_ALVO

    licitacoes_filtradas = []
    vistos = set()
    paginas_pendentes = []

    session = requests.Session()

    for data_busca in dias_para_buscar:
        data_formatada = f"{data_busca[6:8]}/{data_busca[4:6]}/{data_busca[0:4]}"
        print("\n=========================================")
        print(f" Buscando publicacoes do dia {data_formatada}")
        print("=========================================")

        for uf in alvos:
            rotulo_alvo = "BRASIL (todos os estados)" if uf is None else uf
            print(f"-> Mapeando: {rotulo_alvo}")
            pagina_atual = 1
            total_processado = 0
            total_paginas_conhecido = None

            while True:
                params = {
                    "dataInicial": data_busca,
                    "dataFinal": data_busca,
                    "codigoModalidadeContratacao": 6,
                    "pagina": pagina_atual,
                    "tamanhoPagina": TAMANHO_LOTE
                }
                if uf is not None:
                    params["uf"] = uf

                contexto_log = f"Pagina {pagina_atual} de {rotulo_alvo} ({data_formatada})"
                status, dados_json, session = _requisitar_pagina(session, params, contexto_log)

                if status == "vazio":
                    if pagina_atual == 1:
                        print(f"  Sem publicacoes para {rotulo_alvo} neste dia.")
                    break

                if status == "erro":
                    paginas_pendentes.append((data_busca, uf, pagina_atual))
                    # Se já sabemos quantas páginas existem, seguimos para as próximas em vez de perder o resto.
                    if total_paginas_conhecido and pagina_atual < total_paginas_conhecido:
                        pagina_atual += 1
                        time.sleep(random.uniform(1.0, 2.0))
                        continue
                    break

                licitacoes_da_pagina = dados_json.get("data", [])
                if not licitacoes_da_pagina:
                    break

                total_existente = dados_json.get("totalRegistros", 0)
                if total_existente:
                    total_paginas_conhecido = math.ceil(total_existente / TAMANHO_LOTE)

                total_processado += len(licitacoes_da_pagina)
                _processar_licitacoes(
                    licitacoes_da_pagina, session, hoje, licitacoes_filtradas, vistos
                )

                sufixo_total = f"/{total_paginas_conhecido}" if total_paginas_conhecido else ""
                print(
                    f"  Pagina {pagina_atual}{sufixo_total} OK "
                    f"({total_processado}/{total_existente} lidas) | "
                    f"Selecionadas acumulado: {len(licitacoes_filtradas)}"
                )

                if total_paginas_conhecido and pagina_atual >= total_paginas_conhecido:
                    break
                if not total_paginas_conhecido and total_processado >= total_existente:
                    break

                pagina_atual += 1
                time.sleep(random.uniform(1.0, 2.5))

            time.sleep(1.0)

    # Rodada final de recuperação para qualquer página que tenha falhado na primeira passagem.
    if paginas_pendentes:
        print(f"\n=========================================")
        print(f" Reprocessando {len(paginas_pendentes)} pagina(s) pendente(s)...")
        print(f"=========================================")
        ainda_falharam = []

        for data_busca, uf, pagina_atual in paginas_pendentes:
            data_formatada = f"{data_busca[6:8]}/{data_busca[4:6]}/{data_busca[0:4]}"
            rotulo_alvo = "BRASIL" if uf is None else uf
            params = {
                "dataInicial": data_busca,
                "dataFinal": data_busca,
                "codigoModalidadeContratacao": 6,
                "pagina": pagina_atual,
                "tamanhoPagina": TAMANHO_LOTE
            }
            if uf is not None:
                params["uf"] = uf

            contexto_log = f"[Retry] Pagina {pagina_atual} de {rotulo_alvo} ({data_formatada})"
            status, dados_json, session = _requisitar_pagina(session, params, contexto_log)

            if status == "ok":
                licitacoes_da_pagina = dados_json.get("data", [])
                _processar_licitacoes(
                    licitacoes_da_pagina, session, hoje, licitacoes_filtradas, vistos
                )
                print(
                    f"  [OK] Recuperada pagina {pagina_atual} de {rotulo_alvo} ({data_formatada}) | "
                    f"Selecionadas acumulado: {len(licitacoes_filtradas)}"
                )
            elif status == "erro":
                ainda_falharam.append((data_formatada, rotulo_alvo, pagina_atual))

            time.sleep(random.uniform(1.5, 3.0))

        if ainda_falharam:
            print(f"\n[!] {len(ainda_falharam)} pagina(s) nao responderam mesmo apos reprocessamento:")
            for data_fmt, alvo, pag in ainda_falharam:
                print(f"    - {data_fmt} | {alvo} | pagina {pag}")
        else:
            print("\n>>> Todas as paginas pendentes foram recuperadas com sucesso! <<<")

    return licitacoes_filtradas
