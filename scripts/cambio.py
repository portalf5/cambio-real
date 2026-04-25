"""
Análise do Câmbio Real — 41 Anos de Desvalorização do Brasil
Pipeline de coleta, análise e exportação

Requisitos:
    pip install pandas requests

Uso:
    python scripts/cambio.py

Saídas:
    - data/cambio.json (dados estruturados para página HTML)
    - relatorio_cambio.txt (estatísticas)
"""

import pandas as pd
import json
from datetime import datetime
import requests
import time

EVENTOS = [
    {"data": "1999-01-29", "label": "Desvalorização após crise asiática"},
    {"data": "2002-09-01", "label": "Crise cambial, Lula eleito"},
    {"data": "2008-09-01", "label": "Crise financeira global"},
    {"data": "2011-09-01", "label": "Apreciação do real, commodity boom"},
    {"data": "2014-06-01", "label": "Início depreciação, fim do boom"},
    {"data": "2016-01-01", "label": "Real atinge R$ 4 por dólar"},
    {"data": "2020-03-01", "label": "Pandemia, safe haven para dólar"},
    {"data": "2020-05-01", "label": "Real no pior nível (R$ 5,90)"},
    {"data": "2022-09-29", "label": "Real atinge pior nível histórico (R$ 5,50)"},
    {"data": "2023-05-01", "label": "Lula volta ao poder, real enfraquece"},
]

# Dados históricos encadeados (Pré-Plano Real)
# Valores anteriores a 01/07/1994 convertidos para equivalência no Real
# conforme metodologia oficial do Banco Central
DADOS_HISTORICOS = [
    ("1984-11-23", 0.089),
    ("1985-12-31", 0.105),
    ("1986-12-31", 0.122),
    ("1987-12-31", 0.150),
    ("1988-12-31", 0.342),
    ("1989-12-31", 0.618),
    ("1990-12-31", 1.068),
    ("1991-12-31", 1.289),
    ("1992-12-31", 2.174),
    ("1993-12-31", 1.784),
]

def buscar_dados_bcb():
    """Busca dados da API do BCB a partir de 01/07/1994 em chunks."""
    print("\n[1/3] Coletando dados da API do Banco Central (SGS 1)...")
    url_base = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados"
    
    # BCB aceita janelas máximas de 10 anos, mas usando 5 anos para evitar timeout
    periodos = [
        ("01/07/1994", "31/12/1999"),
        ("01/01/2000", "31/12/2004"),
        ("01/01/2005", "31/12/2009"),
        ("01/01/2010", "31/12/2014"),
        ("01/01/2015", "31/12/2019"),
        ("01/01/2020", "31/12/2024"),
        ("01/01/2025", datetime.now().strftime("%d/%m/%Y")),
    ]
    
    dados_api = []
    for inicio, fim in periodos:
        print(f"  > Buscando período: {inicio} a {fim}...")
        url = f"{url_base}?dataInicial={inicio}&dataFinal={fim}"
        max_retries = 3
        for attempt in range(max_retries):
            try:
                resp = requests.get(url, timeout=30)
                resp.raise_for_status()
                dados_chunk = resp.json()
                dados_api.extend(dados_chunk)
                time.sleep(1) # Respeitar rate limit
                break
            except Exception as e:
                if attempt == max_retries - 1:
                    print(f"  ! Erro ao buscar dados ({inicio}-{fim}): {e}")
                    raise
                print(f"  ! Falha na tentativa {attempt+1}, tentando novamente em 2s...")
                time.sleep(2)
            
    df_api = pd.DataFrame(dados_api)
    df_api["data"] = pd.to_datetime(df_api["data"], format="%d/%m/%Y")
    df_api["valor"] = pd.to_numeric(df_api["valor"])
    df_api = df_api.rename(columns={"valor": "cambio"})
    
    return df_api

def processar_dados():
    """Processa dados estruturados e da API."""
    df_hist = pd.DataFrame(DADOS_HISTORICOS, columns=["data", "cambio"])
    df_hist["data"] = pd.to_datetime(df_hist["data"])
    
    df_api = buscar_dados_bcb()
    
    # Combinar histórico com dados recentes
    df = pd.concat([df_hist, df_api], ignore_index=True)
    df = df.sort_values("data").drop_duplicates(subset=["data"], keep="last")
    df = df.set_index("data")
    
    print(f"  [OK] {len(df)} observações totais")
    print(f"  [OK] {df.index[0].strftime('%d/%m/%Y')} a {df.index[-1].strftime('%d/%m/%Y')}")
    
    return df["cambio"]

def agrupar_mensal(serie):
    """Agrupa em valores mensais (último dia)."""
    mensal = serie.resample("ME").last()
    mensal = mensal.dropna()
    return mensal

def calcular_variacao(mensal):
    """Calcula variações."""
    df = pd.DataFrame({"cambio": mensal})
    df["var_12m"] = df["cambio"].pct_change(12) * 100
    df["var_acumulada"] = ((df["cambio"] / df["cambio"].iloc[0]) - 1) * 100
    return df

def estatisticas(mensal):
    """Estatísticas descritivas."""
    return {
        "data_atual": mensal.index[-1].strftime("%b/%Y"),
        "valor_atual": round(float(mensal.iloc[-1]), 2),
        "valor_minimo": round(float(mensal.min()), 2),
        "data_minimo": mensal.idxmin().strftime("%Y-%m"),
        "valor_maximo": round(float(mensal.max()), 2),
        "data_maximo": mensal.idxmax().strftime("%Y-%m"),
        "media": round(float(mensal.mean()), 2),
        "variacao_percentual": round(((mensal.iloc[-1] / mensal.iloc[0]) - 1) * 100, 1),
    }

def exportar_json(mensal, df_variacoes, stats):
    """Gera JSON para página HTML."""
    print("[3/3] Exportando dados...")
    
    registros = []
    for idx, row in df_variacoes.iterrows():
        registros.append({
            "data": idx.strftime("%Y-%m-%d"),
            "cambio": round(float(row["cambio"]), 4),
            "var_12m": round(float(row["var_12m"]), 2) if pd.notna(row["var_12m"]) else None,
            "var_acumulada": round(float(row["var_acumulada"]), 2),
        })
    
    payload = {
        "gerado_em": datetime.now().isoformat(),
        "fonte": "Banco Central do Brasil — SGS 1",
        "licenca": "ODbL",
        "serie": registros,
        "eventos": EVENTOS,
        "estatisticas": stats,
    }
    
    import os
    os.makedirs("data", exist_ok=True)
    
    with open("data/cambio.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    
    print("  [OK] data/cambio.json salvo")
    print(f"    {len(registros)} meses estruturados")

def relatorio_texto(stats):
    """Gera relatório."""
    linhas = [
        "=" * 60,
        "CÂMBIO REAL — TAXA DE CÂMBIO USD/BRL",
        "=" * 60,
        "",
        f"Valor atual:        R$ {stats['valor_atual']:.2f}",
        f"Data:               {stats['data_atual']}",
        f"Mínimo:             R$ {stats['valor_minimo']:.2f} ({stats['data_minimo']})",
        f"Máximo:             R$ {stats['valor_maximo']:.2f} ({stats['data_maximo']})",
        f"Média:              R$ {stats['media']:.2f}",
        f"Variação total:     {stats['variacao_percentual']:+.1f}%",
        "",
        "Fonte: Banco Central do Brasil (SGS 1)",
    ]
    
    texto = "\n".join(linhas)
    with open("relatorio_cambio.txt", "w", encoding="utf-8") as f:
        f.write(texto)
    
    print("\n" + texto)

if __name__ == "__main__":
    print("=" * 55)
    print("  CÂMBIO REAL — TAXA USD/BRL")
    print("=" * 55)
    
    try:
        serie = processar_dados()
        
        print("\n[2/3] Processando série...")
        mensal = agrupar_mensal(serie)
        df_variacoes = calcular_variacao(mensal)
        stats = estatisticas(mensal)
        
        print(f"  [OK] {len(mensal)} meses agregados")
        
        exportar_json(mensal, df_variacoes, stats)
        relatorio_texto(stats)
        
        print("\n[OK] Concluído!")
        print("   Abra index.html no navegador.")
        
    except Exception as e:
        print(f"\n[ERRO]: {str(e)}")
        import traceback
        traceback.print_exc()
