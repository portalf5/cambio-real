# O dólar triplicou de preço enquanto você dormia

**Reportagem de dados interativa, Portal F5**  
Por **Wederson Marinho** · Jornalista e cientista de dados (ORCID: 0009-0004-6401-3465)

Análise da série histórica de câmbio USD/BRL do Banco Central do Brasil mostrando como cada crise econômica desvalorizou o real.

**Acesse a reportagem:** https://portalf5.github.io/cambio-real

---

## Visão geral

A série de câmbio é cronologia da economia brasileira. Cada pico, cada vale corresponde a um choque real. Desvalorização em 1999, crise cambial em 2002, apreciação entre 2004 e 2011, depreciação acelerada a partir de 2014, pandemia em 2020. Tudo está registrado na curva.

O real desvalorizou aproximadamente 60x frente ao dólar entre junho de 1984 e abril de 2026.

---

## Dados e fontes

### Série principal

| Código | Fonte | Descrição |
|--------|-------|-----------|
| SGS 1 | Banco Central do Brasil | Taxa de câmbio USD/BRL (cotação de venda) |

Unidade: reais por dólar  
Periodicidade: diária (agregada em mensal para análise)  
Início: junho de 1984  
Série contínua: 41 anos de história  

API pública: `https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados`  
Portal: [dadosabertos.bcb.gov.br](https://dadosabertos.bcb.gov.br)  
| Licença | ODbL (Open Data Commons Open Database License) |

---

## Como reproduzir

### 1. Instalar dependências (versões pinadas)
```bash
pip install -r requirements.txt
```

Ou manualmente:
```bash
pip install pandas==2.1.4 requests==2.31.0
```

### 2. Rodar o script
```bash
python scripts/cambio.py
```

O script coleta a série via API do Banco Central em chunks de 10 anos (limite da API), calcula variações acumuladas, e exporta `data/cambio.json`.

### 3. Abrir a reportagem
A página HTML lê `data/cambio.json` automaticamente. Se o arquivo não existir, tenta carregar direto da API do BCB.

---

## Licenças

**Dados:** ODbL — Open Data Commons Open Database License (Banco Central do Brasil)  
**Código:** MIT License  
**DOI:** [10.5281/zenodo.19751147](https://doi.org/10.5281/zenodo.19751147)

---

## Como citar

Se você utilizar estes dados ou código em sua pesquisa ou reportagem, por favor utilize a seguinte referência:

**Formato APA:**
> Marinho, W. (2026). Análise da Série Histórica de Câmbio USD/BRL: Dinâmica Cambial e Desvalorização do Real (1984-2026) [Data set]. Portal F5. https://doi.org/10.5281/zenodo.19751147

**BibTeX:**
```bibtex
@software{marinho_cambio_2026,
  author = {Marinho, Wederson},
  title = {Análise da Série Histórica de Câmbio USD/BRL: Dinâmica Cambial e Desvalorização do Real (1984-2026)},
  url = {https://github.com/portalf5/cambio-real},
  doi = {10.5281/zenodo.19751147},
  year = {2026}
}
```

---

## Portal F5

Jornalismo econômico e de dados com foco em clareza, contexto e independência editorial.

