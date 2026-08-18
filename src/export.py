# Importa o módulo 'os' para manipular caminhos e verificar diretórios no disco.
import os
# Importa a biblioteca 'pandas' sob o apelido 'pd' para construção do DataFrame tabular.
import pandas as pd
# Importa 'datetime' para marcação temporal do nome de arquivo exportado.
from datetime import datetime
# Importa classes do 'openpyxl' para aplicar modelagem de interface gráfica e estilização de bordas no grid.
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
# Importa função nativa para indexação escalar entre numerais e notação alfabética exigida por planilhas digitais.
from openpyxl.utils import get_column_letter

# Importa as configurações temporais explícitas para roteamento assertivo da nomenclatura do arquivo em disco.
from src.config import BUSCAR_MES_TODO, BUSCAR_ULTIMOS_7_DIAS, BUSCAR_APENAS_HOJE

# Delimita a função subsidiária operada com finalidade exclusiva de converter estruturas de dicionários e renderizar visualmente as saídas em binário Excel.
def exportar_para_excel(dados):
    # Avalia a inexistência de estruturas submetidas validando listas vazias precocemente.
    if not dados:
        # Informa via terminal a negação de gravação física mitigando a criação de arquivos vazios corrompidos.
        print("\n[!] Nenhuma oportunidade foi encontrada no periodo. Planilha nao gerada.")
        # Quebra a hierarquia chamadora do bloco e devolve o fluxo de processamento nulo ao kernel.
        return

    # Inicia a captura dinâmica e processa o caminho relativo da pasta de dados encapsulada dentro do próprio projeto para máxima portabilidade Cloud/Local.
    pasta_destino = os.path.join(os.getcwd(), "data", "output")
    # Examina os blocos do sistema operacional negando a ocorrência caso o diretório final estipulado ainda se faça inexistente.
    if not os.path.exists(pasta_destino): 
        # Cria fisicamente as pastas e ramificações requeridas no caminho do terminal base corrente.
        os.makedirs(pasta_destino)
        
    # Obtém o cronômetro local parametrizando um rótulo temporal limpo sem ruídos padronizado ano-mês-dia horas-minutos.
    data_arquivo = datetime.now().strftime('%Y-%m-%d_%H-%M')
    
    # Aciona condicional em relação à configuração global declarada no pré-processamento para a nomeação semântica do arquivo.
    if BUSCAR_MES_TODO:
        # Define sufixo que identifica escopo generalista expandido ao mês fiscal.
        suffix = "mes_inteiro"
    # Aciona condicional em relação à configuração retroativa flexível ativada.
    elif BUSCAR_ULTIMOS_7_DIAS:
        # Define sufixo demarcando uma janela restrita à competência comercial de 7 dias úteis.
        suffix = "ultimos_7_dias"
    # Aciona condicional focada em coleta exclusiva à data corrente.
    elif BUSCAR_APENAS_HOJE:
        # Define sufixo demarcando varredura exclusiva focada em extração estrita diária.
        suffix = "hoje"
    # Conclui com escopo falback de contingência regular.
    else:
        # Define sufixo demarcando execução não parametrizada explícita.
        suffix = "teste_padrao"
        
    # Processa o nome final contendo hierarquias relativas, sufixos dinâmicos e formato operacional restrito de extensão .xlsx.
    caminho_final = os.path.join(pasta_destino, f"licitacoes_{suffix}_{data_arquivo}.xlsx")
    
    # Inicializa instância da biblioteca de análise matricial injetando a coleção final validada provida pelo motor de extração.
    df = pd.DataFrame(dados)
    # Abre o bloco isolado da classe ExcelWriter estipulando e vinculando o motor de interpretação openpyxl capaz de gerar folhas binárias e atributos visuais vetoriais.
    with pd.ExcelWriter(caminho_final, engine='openpyxl') as writer:
        # Injeta o bloco referencial no arquivo Excel gerado na memória suprimindo a criação indesejada dos índices numéricos alocativos originados nativamente pelo pacote Pandas.
        df.to_excel(writer, sheet_name='Oportunidades', index=False)
        # Seleciona as ramificações de abas apontando exclusivamente o escopo contido sob a chave de nome 'Oportunidades' instanciando-a para mutação visual.
        worksheet = writer.sheets['Oportunidades']
        
        # Estipula a sequência HEX padrão representativa de tom escuro de matriz corporativa base em padrão de conformidade institucional.
        cor_cabecalho = "1A365D"  
        # Evoca a configuração padronizada contendo atributos determinantes formatação bold=True e caracteres alvos definidos como ffffff (branco escalar).
        font_cabecalho = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
        # Fixa o tipo de preenchimento imposto na área delimitadora aplicando coloração linear sólida (solid) prevenindo anomalias e quebra visual no interpretador de matrizes nativo Microsoft.
        fill_cabecalho = PatternFill(start_color=cor_cabecalho, end_color=cor_cabecalho, fill_type="solid")
        
        # Desencadeia o repetidor posicional atrelado e limitado estritamente ao eixo X identificando a totalidade extensiva correspondente às instâncias declaradas do DataFrame primário.
        for col_idx in range(1, len(df.columns) + 1):
            # Obtém a coordenada estática iterativa cruzando eixo constrito [linha_base_zero+1] contra coordenada variável correspondente à iteração do passo em loop.
            cell = worksheet.cell(row=1, column=col_idx)
            # Aciona método interno do módulo openpyxl sobrescrevendo os padrões base da célula alvo utilizando compilação pré-estabelecida da instância Font.
            cell.font = font_cabecalho
            # Submete matriz perimetral à injeção RGB transcrevendo padronização unicolor da constante fill declarada nas propriedades superiores do escopo isolado corrente.
            cell.fill = fill_cabecalho
            # Aciona a função conversora alfa-numérica importada, mutando index int, transcrevendo a propriedade algorítmica ordinal (ex: int 1) para chave indexadora alfabética correspondente do software Excel (ex: A).
            col_letter = get_column_letter(col_idx)
            # Intercepta os atributos visuais de coluna acessando o dictionary column_dimensions e impõe superposição dimensional horizontal fixada perfeitamente na limitação preestabelecida de tamanho de 25 caracteres visíveis.
            worksheet.column_dimensions[col_letter].width = 25

    # Aciona a diretriz I/O do sistema de exibições do compilador, injetando feedback instantâneo de sucesso para monitoramento e validação de término sistêmico.
    print(f"\n>>> PLANILHA GERADA COM EXTREMO SUCESSO! <<<")
    # Submete e converte o caminho virtual relativo validado à representação local em modo absoluto no terminal visando simplificar acesso físico humano ao objeto binário extraído do fluxo primário de processamentos.
    print(f"Salva na raiz do projeto em: {caminho_final}")