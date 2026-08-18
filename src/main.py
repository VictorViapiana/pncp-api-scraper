# Importa o módulo gerenciador de requisições base do interpretador para atuação em regras de avisos sistêmicos de conectividade insegura de bypass e instabilidades decorrentes.
import urllib3

# Importa o componente atômico de busca oriundo da arquitetura isolada do módulo scraper que detém responsabilidade integral de comunicação web, tráfego de redes HTTP/TLS e parser de documentos HTML/JSON governamentais.
from src.scraper import buscar_licitacoes_filtradas

# Importa componente unívoco oriundo do pacote independente export, incubido estritamente do engessamento de coleções processadas, serialização e despejo em matrizes gráficas I/O tipo Office Open XML Worksheet via manipulações lógicas do openpyxl engine e DataFrames padronizados Pandas.
from src.export import exportar_para_excel

# Confirma, checa e processa todo fluxo contido se o escopo de entrada derivar e equivaler ao main module instanciado diretamente via terminal bash ou processamento cronológico daemon.
if __name__ == "__main__":
    # Comanda desabilitação estrita mitigando os alertas logarítmicos e visuais (InsecureRequestWarning) que declaram ocorrência de conectividade não verificada, suprimindo o retorno visual causado pelo uso da flag de permissividade intencional verify=False requerida na etapa SSL HTTP bypass corporativo em instâncias de rede restritivas.
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    # Inicia armazenamento alocativo ativando e submetendo rotinas da classe importada primária em chamadas de base síncronas retendo integralidade dos escopos processados na memória cache sob variável unificadora abstrata centralizada em contexto da aplicação ativa.
    dados_coletados = buscar_licitacoes_filtradas()
    
    # Adiciona divisória de traços puramente estéticos imprimindo string replicativa linear via overload de multiplicadores promovendo despoluição segmentar explícita entre blocos I/O do ambiente grid base adotado pelo terminal do processo host.
    print("-" * 70)
    
    # Aciona módulo exportador dependente transferindo parâmetro das instâncias validadas na listagem do scraper ao núcleo OpenPyXL, providenciando conversão, formatação visual nativa finalística e finalização completa do processamento do daemon mediante arquivamento binário seguro isolado.
    exportar_para_excel(dados_coletados)