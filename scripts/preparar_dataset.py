import pandas as pd
from pathlib import Path

# -----------------------------
# CONFIGURAÇÕES DE CAMINHOS
# -----------------------------
BASE_DIR = Path(r"C:\Users\moise\OneDrive\Documentos\PRF_Acidentes")
ARQUIVO_RAW = BASE_DIR / "Dataset" / "prf_acidentes2025.csv"
RESULT_DIR = BASE_DIR / "resultados"
RESULT_DIR.mkdir(exist_ok=True)  # cria pasta de resultados se não existir

# -----------------------------
# FUNÇÕES AUXILIARES
# -----------------------------
def carregar_dados(caminho_arquivo: Path) -> pd.DataFrame:
    """Carrega o CSV com tratamento de encoding e separador."""
    df = pd.read_csv(caminho_arquivo, sep=";", encoding="latin1", quotechar='"')
    # Padronizar nomes de colunas
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df

def tratar_dados(df: pd.DataFrame) -> pd.DataFrame:
    """Trata dados: datas, valores nulos, colunas derivadas."""
    # Converter coluna de data
    df['data_inversa'] = pd.to_datetime(df['data_inversa'], errors='coerce', dayfirst=True)
    
    # Criar colunas derivadas
    df['ano'] = df['data_inversa'].dt.year
    df['mes'] = df['data_inversa'].dt.month
    df['dia_da_semana'] = df['data_inversa'].dt.day_name(locale='pt_BR')

    # Tratar valores nulos em colunas importantes
    colunas_texto = ['causa_principal', 'tipo_acidente']
    for col in colunas_texto:
        if col in df.columns:
            df[col] = df[col].fillna('Desconhecido')

    # Transformar horário em datetime só com hora:minuto
    if 'horario' in df.columns:
        df['hora'] = pd.to_datetime(df['horario'], format='%H:%M:%S', errors='coerce').dt.hour

    return df

def salvar_csv(df: pd.DataFrame, caminho: Path, index: bool = False):
    """Salva dataframe em CSV com encoding e separador padrão."""
    df.to_csv(caminho, index=index, sep=';', encoding='latin1')

def gerar_resumos(df: pd.DataFrame):
    """Gera e imprime análises resumidas do dataset."""
    print("Dataset limpo importado com sucesso!\n")
    print(df.info())
    print(df.head())

    # Top 10 causas de acidentes
    if 'causa_acidente' in df.columns:
        top_causas = df['causa_acidente'].value_counts().head(10)
        print("\nTop 10 causas de acidentes:")
        for i, (causa, qtd) in enumerate(top_causas.items(), start=1):
            print(f"{i}. {causa}: {qtd} acidentes")
        salvar_csv(top_causas, RESULT_DIR / "top_causas.csv")

    # Contagem de acidentes por município
    if 'municipio' in df.columns:
        top_municipios = df['municipio'].value_counts().head(10)
        print("\nTop 10 municípios com mais acidentes:")
        print(top_municipios)
        salvar_csv(top_municipios, RESULT_DIR / "top_municipios.csv")

    # Contagem por hora
    if 'hora' in df.columns:
        acidentes_por_hora = df['hora'].value_counts().sort_index()
        print("\nNúmero de acidentes por hora do dia:")
        for hora, qtd in acidentes_por_hora.items():
            print(f"{int(hora)}h: {qtd} acidentes")
        salvar_csv(acidentes_por_hora, RESULT_DIR / "acidentes_por_hora.csv")

# -----------------------------
# EXECUÇÃO PRINCIPAL
# -----------------------------
def main():
    df = carregar_dados(ARQUIVO_RAW)
    df = tratar_dados(df)
    salvar_csv(df, RESULT_DIR / "prf_acidentes_limpo.csv")
    gerar_resumos(df)

if __name__ == "__main__":
    main()
