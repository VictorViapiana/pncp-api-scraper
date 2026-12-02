# 📊 PNCP API Scraper & Automação de Licitações (Python + curl_cffi)

## 🎯 Visão geral
Este projeto é uma solução de Engenharia de Dados e Web Scraping que extrai, filtra e organiza oportunidades de licitação públicas diretamente da API do Portal Nacional de Contratações Públicas (PNCP).

Diferente da automação tradicional baseada em interface, este robô se comunica direto com o backend do governo. Ele tem um filtro de dois níveis (leitura rasa e leitura profunda) baseado em palavras-chave positivas e negativas, e usa **TLS Fingerprinting** para passar por Web Application Firewalls (WAF) e proteções anti-bot.

---

## Como executar

O robô consulta a API pública do PNCP. Não precisa de login, chave ou cadastro. Precisa de internet e de Python 3.10 ou superior. Funciona no Windows, no Mac e no Linux.

Os comandos abaixo devem ser executados na pasta raiz do projeto (a pasta que contém `src/` e `requirements.txt`).

### Instalação

```bash
python -m venv .venv
```

No Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

No Mac ou Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### Execução

```bash
python -m src.main
```

Esse é o comando certo. `python src/main.py` falha, porque o projeto importa os módulos como pacote `src`.

Deixe o terminal aberto até o fim. A varredura consulta um dia por vez e faz uma pausa curta entre as páginas para não sobrecarregar a API. Uma busca de vários dias pode levar bastante tempo. Enquanto os 27 estados estiverem selecionados, a consulta é feita para o Brasil inteiro de uma vez, e o terminal mostra o progresso neste formato:

```text
-> Mapeando: BRASIL (todos os estados)
  Pagina 1/35 OK (50/1729 lidas) | Selecionadas acumulado: 1
```

`Selecionadas acumulado` é o total de oportunidades que passaram nos filtros até aquele momento. Se alguma página falhar após as tentativas com espera progressiva, o robô guarda essa página e tenta recuperá-la novamente no final da execução.

### O que ajustar antes de rodar

Tudo fica em `src/config.py`. Não há variáveis de ambiente.

**Período.** Deixe apenas uma destas três variáveis como `True`:

| Variável | O que busca |
| --- | --- |
| `BUSCAR_APENAS_HOJE` | Somente o dia atual. No fim de semana, usa a sexta-feira anterior. |
| `BUSCAR_ULTIMOS_7_DIAS` | Os últimos 7 dias corridos, pulando sábado e domingo. É o padrão atual. |
| `BUSCAR_MES_TODO` | Do dia 1º do mês até hoje, somente dias úteis. |

Se as três estiverem `False`, o robô termina sem gerar planilha.

**Recorte.** A busca cobre os 27 estados (`ESTADOS_ALVO`) e apenas a modalidade Pregão Eletrônico. Se você reduzir a lista de estados, o robô passa a consultar estado por estado. Para limitar a busca, edite a lista de siglas.

**Filtro comercial.** `NEGATIVE_KEYWORDS` descarta editais fora de escopo (obra, alimento, veículo e outros). `POSITIVE_KEYWORDS` mantém só o que cita termos de TI, como API, SaaS, ERP e integração. O edital também precisa estar com o prazo de proposta ainda aberto. Para mudar o perfil da planilha, edite essas duas listas.

### Planilha gerada

O arquivo sai em `data/output/`, com nome neste formato:

```text
licitacoes_<periodo>_<AAAA-MM-DD_HH-MM>.xlsx
```

O período no nome é `hoje`, `ultimos_7_dias` ou `mes_inteiro`. A aba se chama `Oportunidades` e traz prioridade, status do prazo, data limite, UF, órgão, CNPJ, unidade compradora, modalidade, número do processo, valor estimado, palavras-chave encontradas, objeto da compra e o link direto do edital no PNCP.

Se nenhum edital passar nos filtros, o robô avisa no terminal e não cria arquivo. As planilhas não entram no Git.

---

## 🛠️ Tecnologias usadas
* **Python** – Arquitetura principal e lógica de ETL
* **curl_cffi** – Cliente HTTP com emulação de TLS/JA3 (contorno de WAF)
* **Pandas** – Manipulação de dados e estruturação em DataFrame
* **OpenPyXL** – Estilização avançada do Excel, ajuste de colunas e formatação visual

---

## 📊 Estrutura da automação (pipeline)
O robô executa um pipeline ETL de várias etapas:
1. **Inteligência temporal:** calcula as datas da busca a partir das variáveis em `src/config.py` (hoje, os últimos 7 dias corridos sem fins de semana, ou o mês atual).
2. **Evasão de WAF e conexão:** usa `curl_cffi` para simular o handshake criptográfico do Google Chrome, evitando bloqueios HTTP 400/403 de Cloudflare e de servidores do governo (Serpro).
3. **Leitura rasa (filtro de velocidade):** lê os metadados de cada edital e descarta na hora os que citam termos da lista negativa (por exemplo, construção civil, alimentos, insumos médicos).
4. **Leitura profunda (deep fetch):** para os editais que passam, busca o objeto completo da licitação nas rotas internas da API.
5. **Avaliação por palavras-chave:** procura termos de alto valor para TI (por exemplo, API, SaaS, Cloud, ERP) no texto completo e valida o prazo de proposta.

---

## 📈 Saída em planilha
Os dados são exportados para um relatório Excel pronto para uso executivo:
* **Identidade visual:** cabeçalho com cor hexadecimal (#1A365D), fonte Segoe UI branca em negrito e bordas em grade.
* **Colunas de largura fixa:** cada coluna tem largura 25, para a planilha continuar legível no Excel.
* **Informação acionável:** inclui link direto para a página oficial de cada edital no PNCP e o status exato do prazo.

---

## 🧠 Principais recursos e otimizações
* **Emulação de TLS Fingerprint:** contorna mecanismos de detecção de bots sem o custo de navegadores headless.
* **Separação de responsabilidades (SoC):** arquitetura modular dividindo configuração, lógica de coleta, exportação e fluxo principal.
* **Caminhos portáveis:** caminhos relativos (`os.path`), então o mesmo comando funciona no Windows, no Mac e no Linux. A pasta da planilha é criada automaticamente na primeira exportação.
* **Tolerância a falhas:** retentativas com espera progressiva e reprocessamento das páginas que falharem, para lidar com a instabilidade da API do governo.

---

## 📁 Estrutura do projeto
```text
pncp-api-scraper/
├── data/
│   └── output/                  # Planilhas geradas na execução (não versionadas)
├── src/
│   ├── config.py                # Período, estados e palavras-chave
│   ├── scraper.py               # Consulta à API do PNCP e filtro
│   ├── export.py                # Geração da planilha Excel
│   └── main.py                  # Ponto de entrada
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Objetivo do projeto
Este projeto foi desenvolvido para demonstrar capacidades de Backend em nível avançado, saindo da automação de interface para Engenharia de Dados com APIs. Destaca modularidade, estruturação de dados e conceitos de segurança de rede (contorno de WAF).

---

## 🤝 Contribuições
Contribuições, issues e sugestões de funcionalidades são bem-vindas! Sinta-se à vontade para abrir uma issue no repositório.

---

## 📎 Autor
Desenvolvido por **Victor Viapiana**

* **GitHub:** [https://github.com/VictorViapiana](https://github.com/VictorViapiana)
