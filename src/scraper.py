# Importa o módulo 'time' para aplicar pausas de execução no algoritmo.
import time
# Importa o módulo 'random' para gerar números e escolhas aleatórias.
import random
# Importa 'requests' da biblioteca 'curl_cffi' para emular a assinatura TLS do Google Chrome.
from curl_cffi import requests
# Importa 'datetime' e 'timedelta' para realizar operações matemáticas com datas.
from datetime import datetime, timedelta

# Importa de forma explícita as constantes de configuração do módulo central.
from src.config import (
    BUSCAR_MES_TODO, BUSCAR_ULTIMOS_7_DIAS, BUSCAR_APENAS_HOJE, 
    TAMANHO_LOTE, ESTADOS_ALVO, LISTA_USER_AGENTS, 
    NEGATIVE_KEYWORDS, POSITIVE_KEYWORDS
)

# Declara a função principal que executa a extração e filtragem das licitações.
def buscar_licitacoes_filtradas():
    # Define a URL base da API pública do Portal Nacional de Contratações Públicas (PNCP).
    url = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
    
    # Captura a data e a hora exatas do momento da execução do script.
    hoje = datetime.now()
    # Substitui o dia da data atual por 1 para estabelecer o primeiro dia do mês corrente.
    inicio_do_mes = hoje.replace(day=1)
    # Inicializa uma lista vazia que armazenará as datas alvo da busca.
    dias_para_buscar = []
    
    # Verifica se a configuração de busca mensal está ativada.
    if BUSCAR_MES_TODO:
        # Define o dia inicial do loop como o primeiro dia do mês.
        dia_corrente = inicio_do_mes
        # Inicia um loop que continua até o dia corrente atingir a data de hoje.
        while dia_corrente <= hoje:
            # Verifica se o dia corrente é um dia útil (0 a 4 representam segunda a sexta).
            if dia_corrente.weekday() < 5:
                # Formata a data para o padrão 'AAAAMMDD' e insere na lista de busca.
                dias_para_buscar.append(dia_corrente.strftime('%Y%m%d'))
            # Adiciona um dia à variável corrente para avançar no loop.
            dia_corrente += timedelta(days=1)
        # Imprime no terminal o aviso de início da varredura mensal com as datas formatadas.
        print(f"Iniciando varredura MENSAL (Dias Uteis) de {inicio_do_mes.strftime('%d/%m/%Y')} ate {hoje.strftime('%d/%m/%Y')}...")
        
    # Verifica se a configuração de busca dos últimos 7 dias está ativada.
    elif BUSCAR_ULTIMOS_7_DIAS:
        # Inicia um loop de 0 a 6 para retroceder até 7 dias no tempo.
        for i in range(7):
            # Subtrai 'i' dias da data de hoje para determinar a data alvo.
            dia_alvo = hoje - timedelta(days=i)
            # Confirma se a data alvo cai em um dia útil (segunda a sexta).
            if dia_alvo.weekday() < 5: 
                # Formata e insere a data alvo na lista de busca.
                dias_para_buscar.append(dia_alvo.strftime('%Y%m%d'))
        # Inverte a ordem da lista para processar da data mais antiga para a mais recente.
        dias_para_buscar.reverse() 
        # Imprime no terminal o aviso de início da varredura semanal.
        print(f"Iniciando varredura dos ULTIMOS 7 DIAS UTEIS...")
        
    # Verifica se a configuração de busca exclusiva para o dia corrente está ativada.
    elif BUSCAR_APENAS_HOJE:
        # Verifica se a data atual corresponde a um dia útil.
        if hoje.weekday() < 5:
            # Formata e anexa a data corrente à lista de execução.
            dias_para_buscar.append(hoje.strftime('%Y%m%d'))
            # Imprime no console a confirmação do escopo diário estabelecido.
            print(f"Iniciando varredura EXCLUSIVA para o dia atual ({hoje.strftime('%d/%m/%Y')})...")
        # Executa caso a data atual recaia sobre sábado ou domingo (dias sem publicação estatal).
        else:
            # Executa a retroação matemática para a última sexta-feira útil garantindo a coleta de dados válidos.
            data_sexta_feira = hoje - timedelta(days=hoje.weekday() - 4)
            # Formata e anexa a data retroativa calculada à lista de execução.
            dias_para_buscar.append(data_sexta_feira.strftime('%Y%m%d'))
            # Imprime no console o recálculo efetuado informando a varredura da última data útil viável.
            print(f"Fim de semana detectado. Iniciando varredura para a ultima sexta-feira útil ({data_sexta_feira.strftime('%d/%m/%Y')})...")
    
    # Inicia a lista vazia que receberá os dicionários com os dados finais aprovados.
    licitacoes_filtradas = [] 
    
    # Instancia uma sessão HTTP para reutilizar conexões e melhorar a performance de rede.
    session = requests.Session()
    
    # Inicia a iteração sobre cada data armazenada na lista de busca.
    for data_busca in dias_para_buscar:
        # Imprime uma linha de separação visual no terminal.
        print(f"\n=========================================")
        # Exibe a data atual do loop devidamente formatada.
        print(f" Buscando publicacoes do dia {data_busca[6:8]}/{data_busca[4:6]}/{data_busca[0:4]}")
        # Imprime o fechamento da separação visual.
        print(f"=========================================")
        
        # Inicia a iteração sobre cada estado alvo configurado na lista importada do config.
        for uf in ESTADOS_ALVO:
            # Imprime no terminal qual estado está sendo processado no momento.
            print(f"-> Mapeando Estado: {uf}")
            # Define o marcador de paginação inicializando-o na página 1.
            pagina_atual = 1
            # Zera o contador de registros processados para o estado atual.
            total_processado = 0  
            
            # Inicia um loop infinito que gerencia a transição das páginas da API.
            while True:
                # Injeta um User-Agent aleatório nos cabeçalhos da sessão HTTP atual.
                session.headers.update({'User-Agent': random.choice(LISTA_USER_AGENTS)})

                # Monta o dicionário de parâmetros (Query Strings) exigidos pela API do PNCP.
                params = {
                    # Insere a data de início da busca.
                    "dataInicial": data_busca,
                    # Insere a data final da busca (idêntica à inicial).
                    "dataFinal": data_busca,
                    # Especifica o código numérico 6, que representa a modalidade Pregão Eletrônico.
                    "codigoModalidadeContratacao": 6, 
                    # Insere a sigla do estado atual do loop.
                    "uf": uf, 
                    # Define a página de resultados que a API deve retornar.
                    "pagina": pagina_atual,
                    # Define a quantidade máxima de itens solicitados nesta página estipulada no config.
                    "tamanhoPagina": TAMANHO_LOTE
                }
                
                # Define um sinalizador booleano indicando o estado de sucesso da requisição.
                sucesso_na_pagina = False
                
                # Inicia um loop de tentativas (Retry) que executa até 3 vezes.
                for tentativa in range(3): 
                    # Bloco de tratamento de erros para captura de falhas de conexão HTTP.
                    try:
                        # Executa a requisição GET utilizando as propriedades de emulação do Chrome.
                        response = session.get(
                            url, 
                            params=params, 
                            # Define o limite de tempo máximo de espera por uma resposta de rede.
                            timeout=15, 
                            # Exige que a biblioteca curl_cffi simule o TLS Fingerprint do navegador Chrome.
                            impersonate="chrome",
                            # Desativa a validação do certificado SSL local para transpor firewalls de segurança.
                            verify=False 
                        ) 
                        
                        # Avalia se a resposta HTTP indica falha interna nos servidores do host.
                        if response.status_code in [500, 502, 503]:
                            # Impõe uma pausa na execução para evitar o acúmulo de requisições rejeitadas.
                            time.sleep(2)
                            # Pula para a próxima iteração do loop de tentativas.
                            continue 
                            
                        # Lança uma exceção formal caso ocorra algum erro HTTP divergente dos mapeados.
                        response.raise_for_status()
                        # Converte o conteúdo bruto da resposta HTTP em um dicionário Python.
                        dados_json = response.json()
                        # Altera o sinalizador para True informando que a extração obteve sucesso.
                        sucesso_na_pagina = True
                        # Quebra o loop de tentativas imediatamente.
                        break 
                        
                    # Captura qualquer exceção originada durante a execução do bloco 'try'.
                    except Exception:
                        # Executa uma pausa para estabilização de rede antes de tentar novamente.
                        time.sleep(2)
                
                # Avalia a flag indicando se todas as três tentativas de requisição falharam.
                if not sucesso_na_pagina:
                    # Exibe o alerta no terminal notificando o pulo da página defeituosa.
                    print(f"  [X] Pulando pagina {pagina_atual} de {uf} devido a lentidao no servidor.")
                    # Quebra o loop de paginação para forçar o algoritmo a avançar para o próximo estado.
                    break 
                    
                # Extrai a lista estruturada de licitações contida sob a chave de nome 'data'.
                licitacoes_da_pagina = dados_json.get("data", [])
                # Confirma se o objeto extraído retornou um vetor vazio.
                if not licitacoes_da_pagina:
                    # Encerra o loop de paginação por inexistência de mais registros do estado.
                    break 
                
                # Acrescenta o volume de itens validados na iteração ao montante acumulado global do estado.
                total_processado += len(licitacoes_da_pagina)
                
                # Inicia a iteração de processamento atômico sobre cada licitação capturada.
                for licitacao in licitacoes_da_pagina:
                    # Extrai o descritivo de objeto de compra prevendo fallback string em caso de registro nulo.
                    objeto_resumo = licitacao.get('objetoCompra', '') or ''
                    # Extrai a string de informações complementares estabelecendo fallback para nulo.
                    informacao_complementar = licitacao.get('informacaoComplementar', '') or ''
                    # Concatena e normaliza a tipografia em caixa baixa das variáveis textuais capturadas.
                    texto_completo_busca = f"{objeto_resumo} {informacao_complementar}".lower()
                    
                    # Processa o método bool iterando sobre o array de palavras de descarte predefinidas importadas.
                    if any(negativa in texto_completo_busca for negativa in NEGATIVE_KEYWORDS):
                        # Quebra o fluxo do loop para a licitação defeituosa forçando salto à subsequente.
                        continue 
                    
                    # Captura a numeração tributária empresarial (CNPJ) atribuída ao órgão solicitante.
                    cnpj_orgao = licitacao.get('orgaoEntidade', {}).get('cnpj', '')
                    # Isola a estampa cronológica em referência ao ano de competência financeira do edital.
                    ano_compra = licitacao.get('anoCompra', '')
                    # Coleta o dígito de controle primário que individualiza a contratação internamente no governo.
                    seq_compra = licitacao.get('sequencialCompra', '')
                    # Sintetiza os três indicadores supracitados na formulação dinâmica do hiperlink governamental público.
                    link_oficial_pncp = f"https://pncp.gov.br/app/editais/{cnpj_orgao}/{ano_compra}/{seq_compra}"
                    
                    # Delega a variável principal aos dados preliminares atuando como fallback primário.
                    texto_profundo = texto_completo_busca
                    # Preserva o recorte condensado para contingência durante os métodos subsequentes.
                    objeto_final_salvar = objeto_resumo 
                    
                    # Instaura o escopo com tratamento rigoroso a erros voltado ao extrator em profundidade da licitação.
                    try:
                        # Define a URI técnica que dá acesso programático à aba detalhada de especificações do edital.
                        url_detalhe = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj_orgao}/compras/{ano_compra}/{seq_compra}"
                        # Produz a cadência na esteira simulando uma ação real de recarregamento e evadindo bloqueios.
                        time.sleep(random.uniform(0.1, 0.3)) 
                        # Realiza o método GET no repositório individual impondo timeout estrito de 10 segundos.
                        res_detalhe = session.get(url_detalhe, timeout=10, impersonate="chrome", verify=False)
                        
                        # Verifica em caso de conexão sucedida, o código indicativo da resposta HTTP padrão.
                        if res_detalhe.status_code == 200:
                            # Serializa o corpo binário originado pela transação a uma instância de lista mapeada (JSON).
                            dados_detalhe = res_detalhe.json()
                            # Checa a densidade do escopo garantindo a existência do descritivo expansivo.
                            if dados_detalhe.get('objetoCompra'):
                                # Transfere a responsabilidade da variável atribuindo o conteúdo expansivo recém extraído.
                                objeto_final_salvar = dados_detalhe.get('objetoCompra')
                            # Adiciona a contingência aos tópicos de complemento originados pelo parser estendido.
                            info_longa = dados_detalhe.get('informacaoComplementar', '') or ''
                            # Concatena todos os registros adquiridos no deep fetch atualizando a chave de texto final.
                            texto_profundo = f"{texto_profundo} {objeto_final_salvar} {info_longa}".lower()
                    # Neutraliza o gatilho da exceção preservando o comportamento tolerante a perdas do algoritmo.
                    except Exception:
                        # Permite o declínio do deep fetch devolvendo o processamento sem comprometer a lista base.
                        pass 
                    
                    # Computa por list comprehension a correspondência do texto avaliado perante as palavras comerciais.
                    palavras_found = [pos for pos in POSITIVE_KEYWORDS if pos in texto_profundo]
                    
                    # Impõe o fluxo avaliativo garantindo a detecção de ocorrências positivas listadas acima.
                    if palavras_found:
                        # Resgata o indicador limitante da disponibilidade de adesão dos concorrentes da chave JSON.
                        data_fim_envio = licitacao.get('dataEncerramentoProposta', None)
                        # Aplica status indefinido default assegurando que licitações imprecisas sejam etiquetadas.
                        status_propostas = "Nao informado"
                        
                        # Bloqueia a execução avaliativa submetendo-a à confirmação da integridade da data.
                        if data_fim_envio:
                            # Tenta processar o cálculo vetorial temporal da variável extraída.
                            try:
                                # Filtra a fração restrita da string original submetendo ao motor de cálculo datetime nativo.
                                data_fim_dt = datetime.strptime(data_fim_envio[:19], '%Y-%m-%dT%H:%M:%S')
                                # Submete as entidades temporais de hoje vs limite extraído ao condicional relacional binário.
                                if hoje < data_fim_dt:
                                    # Grava aprovação informando conformidade.
                                    status_propostas = "Aberta (Recebendo Propostas)"
                                # Engatilha o reverso lógico.
                                else:
                                    # Grava rejeição declarando esgotamento do ciclo concorrencial.
                                    status_propostas = "Encerrada / Prazo Esgotado"
                            # Capta erros intrínsecos de formatação irregular submetida pelo órgão governamental.
                            except Exception:
                                # Preenche a flag demonstrando conflito operacional de registro temporal.
                                status_propostas = "Erro ao calcular prazo"
                        
                        # Dispara condicional comercial rigoroso submetendo licitações atrasadas à recusa imediata.
                        if status_propostas == "Encerrada / Prazo Esgotado":
                            # Quebra o registro interrompendo o ciclo e retomando ao primeiro bloco do loop atual.
                            continue
                            
                        # Compila as tags identificadas separando via vírgula como base final da coluna 'Palavras-Chave'.
                        palavras_string = ", ".join([p.strip() for p in palavras_found])
                        
                        # Constrói o modelo de objeto unificado designando as instâncias finais destinadas à conversão .xlsx.
                        dados_limpos = {
                            # Rotula todas as variáveis retidas no array como lead premente.
                            "Prioridade": "ALTA", 
                            # Inclui a validação de temporalidade de recepção do certame.
                            "Status Propostas": status_propostas,
                            # Corta e salva rigorosamente apenas o fragmento de dia na notação limítrofe americana.
                            "Prazo Limite Envio": data_fim_envio[:10] if data_fim_envio else "N/A",
                            # Acessa os vetores adjuntos buscando a correspondência local do código federativo do estado.
                            "UF": licitacao.get('unidadeOrgao', {}).get('ufSigla', 'N/A'),
                            # Acessa o vetor atrelado garantindo a captura do indicativo civil oficial e nominal do solicitante.
                            "Órgão": licitacao.get('orgaoEntidade', {}).get('razaoSocial', 'N/A'),
                            # Fornece o parâmetro individualizado extraído do escopo prefacial.
                            "CNPJ do Órgão": cnpj_orgao,
                            # Adentra o vetor ramificado secundário de identificação buscando a designação civil secundária.
                            "Unidade Compradora": licitacao.get('unidadeOrgao', {}).get('nomeUnidade', 'N/A'),
                            # Atribui o método correspondente à solicitação.
                            "Modalidade": licitacao.get('modalidadeNome', 'Pregão'),
                            # Coleta e impõe a série alfa-numérica atribuída internamente no âmbito nacional e federal.
                            "Número do Processo": licitacao.get('numeroControlePNCP', 'N/A'),
                            # Registra o dado flutuante com a capacidade estimativa governamental aprovada para a licitação.
                            "Valor Estimado (R$)": licitacao.get('valorTotalEstimado', 0.0),
                            # Acrescenta o compilado formatado derivado da condicional das palavras buscadas no deep fetch.
                            "Palavras-Chave Encontradas": palavras_string,
                            # Submete à aba Objeto as linhas estendidas da transcrição do material.
                            "Objeto da Compra": objeto_final_salvar, 
                            # Aplica o hiperlink montado à diretriz central para uso humano na etapa final.
                            "Link PNCP": link_oficial_pncp
                        }
                        # Acrescenta a estrutura processada consolidada na lista referencial definitiva do aplicativo.
                        licitacoes_filtradas.append(dados_limpos)
                
                # Executa o resgate da variante identificadora provida pelo servidor quanto ao somatório existencial de editais alocados no banco de dados.
                total_existente = dados_json.get("totalRegistros", 0)
                # Aciona o comando de console informando visualmente o fluxo comparativo atual vs encerramento da listagem.
                print(f"  Pagina {pagina_atual} OK ({total_processado}/{total_existente} lidas) | Selecionadas acumulado: {len(licitacoes_filtradas)}")
                
                # Confirma se o indicador atualizado durante a iteração iguala ou supera o lastro total da base de dados estatal.
                if total_processado >= total_existente:
                    # Invalida o condicional verdadeiro que gerencia a paginação e força liberação.
                    break
                    
                # Incrementa um valor ao cursor virtual designando a preparação algorítmica para invocação do próximo bloco consecutivo.
                pagina_atual += 1
                # Invoca um resfriamento com a técnica nativa de float uniformizado antes da próxima transmissão HTTP.
                time.sleep(random.uniform(1.0, 2.5))
                
            # Produz a cadência rígida no fluxo entre transições governamentais federais de nível hierárquico maior (Estados).
            time.sleep(1.0) 

    # Fornece aos módulos interdependentes o agrupamento validado das estruturas para tratamento tabular.
    return licitacoes_filtradas