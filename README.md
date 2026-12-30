# Observatório End State 2030

Análise independente da tese do documentário **End State 2030** (David Scott Patterson): a IA fica melhor que humanos em todo trabalho até 2028, a produção multiplica por dez em quatro anos e o desemprego permanente vem em seguida.

A página decompõe a tese em oito afirmações, refaz cada número com dados de 2026, reúne a evidência publicada, roda modelos preditivos e projeta quatro cenários para o mundo e para o Brasil até 2036 — com os marcadores que confirmam ou refutam a tese.

## Estrutura

- `app.py` — aplicação Streamlit com todo o conteúdo.
- `data/atualizacoes.json` — histórico das edições mensais (o site lê este arquivo).
- `.streamlit/config.toml` — tema visual.

## Atualização mensal

Todo dia 28: checar os marcadores de falsificação nas fontes originais, reavaliar as probabilidades dos cenários, ajustar as projeções e acrescentar uma entrada em `data/atualizacoes.json`. Se nada mudar, a edição registra isso explicitamente.

## Rodar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Fontes

Todas as fontes estão na aba "Fontes" da aplicação e no documento completo de 23 páginas. Probabilidades são julgamento calibrado, não medição.
