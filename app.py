"""Observatório End State 2030 — site público do estudo.

Conteúdo: análise independente da tese do documentário "End State 2030"
(David Scott Patterson), com evidência publicada, matemática, modelos
preditivos, cenários 2026-2036 (mundo e Brasil) e marcadores de falsificação.

Atualização mensal: data/atualizacoes.json (editado no dia 28 de cada mês).
"""

import json
import math
import os

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Observatório End State 2030",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
  .block-container {padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1150px;}
  .hero {
    padding: 2.4rem 2.2rem; border-radius: 20px;
    background:
      radial-gradient(900px 380px at 12% -10%, rgba(255,107,53,.30), transparent 60%),
      radial-gradient(700px 320px at 95% 0%, rgba(56,189,248,.22), transparent 55%),
      linear-gradient(160deg, #10162b 0%, #0b1020 70%);
    border: 1px solid #232b45;
  }
  .hero h1 {font-size: 2.5rem; line-height: 1.1; margin: 0 0 .5rem 0; letter-spacing: -.02em;}
  .hero .kicker {color:#ff8a5c; font-weight:700; letter-spacing:.14em; font-size:.76rem; text-transform:uppercase;}
  .hero p {color:#b9c2d8; font-size:1.06rem; margin:.4rem 0 0 0; max-width: 74ch;}
  .kpi {background:#151b2e; border:1px solid #232b45; border-radius:14px; padding:1.05rem 1.1rem; height:100%; min-height:140px;}
  .kpi .n {font-size:1.85rem; font-weight:800; color:#ff6b35; line-height:1.05;}
  .kpi .l {font-size:.84rem; color:#b9c2d8; margin-top:.35rem; line-height:1.35;}
  .card {background:#151b2e; border:1px solid #232b45; border-radius:14px; padding:1.1rem 1.2rem; height:100%; min-height:155px;}
  .card h4 {margin:.1rem 0 .45rem 0; font-size:1.02rem;}
  .card p {color:#b9c2d8; font-size:.92rem; margin:0; line-height:1.5;}
  .claim {border-left:3px solid #ff6b35; padding:.15rem 0 .15rem .9rem; margin:.7rem 0;}
  .claim b {color:#ffb08c;}
  .verdict {border-left:4px solid #ff6b35; background:#151b2e; padding:1rem 1.2rem; border-radius:0 12px 12px 0;}
  .small {color:#8f9ab5; font-size:.85rem;}
  .tag {display:inline-block; background:#1d2540; color:#c7d0e6; border:1px solid #2c3654;
        border-radius:999px; padding:.15rem .6rem; font-size:.74rem; margin:0 .3rem .3rem 0;}
  blockquote {border-left:3px solid #38bdf8; color:#c7d0e6;}
  a {color:#7dd3fc;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# --------------------------------------------------------------------------- dados
KPI = [
    ("77,8% a.a.", "é o crescimento que a tese exige por quatro anos seguidos. O mundo cresceu ~3% ao ano entre 2000 e 2025."),
    ("61x", "é o acréscimo médio anual de eletricidade necessário, quatro anos seguidos, para um PIB 10x maior na intensidade atual, comparado ao maior acréscimo anual já registrado fora de rebotes pós-recessão (cerca de 1.100 TWh em 2024)."),
    ("19%", "é o gap de emprego dos jovens de 22 a 25 anos em ocupações expostas à IA nos EUA. É o sinal real que já existe."),
    ("1,31x", "é o PIB mundial projetado para 2036 (faixa 1,14 a 1,54), não 10x em 2030."),
    ("0,0%", "é a probabilidade simulada de a tese completa se cumprir (40 mil simulações)."),
]

AFIRMACOES = [
    ("A1", "IA melhor, mais rápida e mais barata que humanos em todo trabalho", "fim de 2028", "Extrapolação de tendência"),
    ("A2", "A produção econômica dobra", "2026-2028", "Extrapolação"),
    ("A3", "O desemprego sobe só um pouco, porque a maioria se realoca", "2026-2028", "Estimativa"),
    ("A4", "Começa desemprego rápido e permanente", "2028-2030", "Conjectura"),
    ("A5", "A produção cresce ao menos 10 vezes", "janela de 4 anos", "Conjectura quantificada"),
    ("A6", "10 milhões de robôs igualam o trabalho físico dos EUA; 250 milhões, o do mundo", "até 2030", "Aritmética sobre premissas"),
    ("A7", "Um robô entrega 8x um humano (4x horas x 2x produtividade)", "atual", "Premissa técnica"),
    ("A8", "Renda universal igual ao salário médio, paga por imposto sobre vendas", "2030 em diante", "Proposta fiscal"),
]

EVIDENCIAS = {
    "Capacidade": [
        ("Horizonte de tarefas do METR", "Dobra a cada ~7 meses desde 2019, de forma estável."),
        ("De ~4 h no fim de 2026 a ~128 h no fim de 2028", "Extrapolando o ritmo: 16 dias úteis de trabalho contínuo. Transformador para software e escritório, longe de 'todo trabalho'."),
        ("O próprio METR avisa", "Extrapolar o horizonte por mais de alguns anos é frágil."),
    ],
    "Emprego": [
        ("19% de gap relativo", "Emprego de 22 a 25 anos em ocupações expostas à IA nos EUA, abaixo do que seria se acompanhasse colegas menos expostos (Brynjolfsson, Chandar e Chen; dados ADP até jun/2026)."),
        ("O ajuste vem por contratação", "Menos contratação, não mais demissão. Quedas se concentram onde a IA substitui tarefas; onde complementa, o emprego fica estável ou cresce."),
        ("4,0% de desemprego", "EUA em novembro de 2026, com 6,9 milhões de desempregados e participação de 61,8%."),
    ],
    "Exposição": [
        ("~40% do emprego global exposto", "Cerca de 60% nas economias avançadas (FMI). Exposição não é demissão."),
        ("~25% dos empregos transformáveis", "Um em cada quatro no mundo, com 3,3% na faixa de exposição mais alta (OIT, WP 140, 2025)."),
        ("Brasil: 30,6% expostos, 5,4% em alto risco", "Microdados da PNAD (LCA 4Intelligence), contra 3,3% na média global."),
    ],
    "Previsões de especialistas": [
        ("2,5% ao ano", "Crescimento mediano do PIB americano esperado pelo painel do Fed de Chicago (Karger, Kuusela e outros, março/2026)."),
        ("~4,0% ao ano", "No cenário de IA 'rápida' do mesmo painel: desemprego administrável por décadas, não 10x em quatro anos."),
        ("78% ao ano", "O que a tese exige."),
    ],
    "Robótica": [
        ("603.307 robôs industriais", "Instalados no mundo em 2025, recorde; estoque global de ~5 milhões."),
        ("~7.000 humanoides comerciais", "Unidades acima de 140 cm instaladas em 2025 (IFR). A Counterpoint conta 16.000 incluindo modelos menores e de pesquisa."),
        ("90 min a 5 h por carga", "Autonomia publicada em campo. A melhor demonstração de continuidade foi de 200 horas com cinco robôs se revezando em uma estação."),
        ("Preço deixou de ser o gargalo", "Unitree R1 a US\$ 5.900; 1X NEO a US\$ 20.000 em pré-venda. O gargalo é confiabilidade, escopo de tarefa e integração."),
    ],
    "Energia": [
        ("415 TWh → ~945 TWh", "Consumo de data centers de 2024 para 2030, projeção da IEA."),
        ("20% dos projetos", "Podem atrasar por falta de conexão à rede, segundo a IEA."),
        ("297 mil TWh por ano", "Eletricidade necessária para um PIB 10x maior na intensidade atual, contra 29,7 mil TWh consumidos em 2025."),
    ],
}

CENARIOS = [
    {
        "nome": "A. Difusão lenta",
        "prob": "35%",
        "pib": "~1,15x",
        "desemprego": "5-6%",
        "marca": "produtividade sem ruptura",
        "texto": "A IA generativa se espalha como o software se espalhou: a produtividade ganha alguns décimos ao ano, a adoção trava em processos regulados e em trabalho físico, e o impacto visível fica concentrado em ocupações de entrada.",
        "brasil": "Emprego estável, com pressão em administrativo e atendimento; ganhos pequenos e concentrados em grandes empresas; sem pressão fiscal nova.",
        "marcadores": "Horizonte do METR crescendo menos de 4x por ano; instalações anuais de humanoides abaixo de 50 mil até 2028; nenhum país grande criando transferência universal.",
    },
    {
        "nome": "B. Aceleração com realocação",
        "prob": "40%",
        "pib": "1,3-1,4x",
        "desemprego": "6-8% nos picos",
        "marca": "jovens pagam o ajuste",
        "texto": "O cenário mais provável segundo o próprio painel de economistas do Fed de Chicago: crescimento de 3% a 4% ao ano, ganhos grandes em serviços e software, deslocamento real de funções intermediárias e criação de novas ocupações em ritmo suficiente para absorver a maior parte.",
        "brasil": "Desemprego jovem sobe e a informalidade cresce no início; serviços profissionais e agro ganham; a indústria de transformação sofre.",
        "marcadores": "Gap de emprego jovem em ocupações expostas entre 15% e 25% e estável; produtividade horária americana crescendo 2% a 3% ao ano; participação do trabalho na renda caindo 1 a 3 pontos.",
    },
    {
        "nome": "C. Automação rápida com desemprego estrutural",
        "prob": "22%",
        "pib": "1,6-2,0x",
        "desemprego": "10-15%",
        "marca": "renda universal na agenda",
        "texto": "A capacidade avança mais rápido que as instituições: agentes confiáveis executam semanas de trabalho, robôs entram em logística, manufatura e agricultura, e a realocação não acompanha.",
        "brasil": "Deslocamento em logística, comércio, agricultura e back-office; dualização da renda; pressão por renda básica com base de consumo encolhendo.",
        "marcadores": "Desemprego americano acima de 7% por quatro trimestres; participação dos 25-54 anos caindo; instalações anuais de humanoides acima de 300 mil; algum país do G7 aprovando transferência universal em lei.",
    },
    {
        "nome": "D. Ruptura abrupta",
        "prob": "3%",
        "pib": ">2x",
        "desemprego": ">20%",
        "marca": "instituições em choque",
        "texto": "A única rota que se aproxima da tese: um salto de capacidade tão rápido que a produção dobra em poucos anos e o desemprego passa de 20%. Mesmo aqui a economia não chega a 10x em quatro anos, porque energia, cadeia industrial e instituições impõem atraso.",
        "brasil": "Desemprego de dois dígitos com informalidade em massa; colapso de renda nos serviços; crise fiscal com demanda por transferência emergencial.",
        "marcadores": "Crescimento americano acima de 6% por dois anos seguidos; desemprego subindo 3 pontos em doze meses; gasto em data centers acima de 3% do PIB mundial.",
    },
]

BRASIL = [
    ("População ocupada", "103,8 milhões", "PNAD Contínua/IBGE, tri. até nov/2026"),
    ("Taxa de desocupação", "5,0% (mínima da série)", "PNAD Contínua/IBGE"),
    ("Desocupados", "5,5 milhões", "PNAD Contínua/IBGE"),
    ("Rendimento médio real", "R$ 3.843", "PNAD Contínua/IBGE"),
    ("Massa de rendimento", "R$ 394 bilhões/mês", "PNAD Contínua/IBGE"),
    ("Trabalhadores informais", "38,8 milhões (~37%)", "PNAD Contínua/IBGE"),
    ("Ocupados expostos à IA generativa", "30,6% (5,4% em alto risco)", "LCA 4Intelligence / OIT"),
    ("Renováveis na matriz elétrica (2025)", "86,8%", "BEN/EPE 2026"),
    ("Renováveis na geração elétrica (2026)", "90,9%", "OLACDE 2026"),
    ("PIB trimestral (3º tri/2026)", "R$ 3,45 trilhões", "IBGE/Contas Nacionais"),
]

MARCADORES = [
    ("Horizonte de tarefa de agentes (METR)", "≥ 40 horas com 80% de confiabilidade", "31/12/2027", "metr.org, série Time Horizon", "Não confirmado"),
    ("Instalações anuais de humanoides", "≥ 500 mil unidades/ano", "IFR 2027-2028", "IFR World Robotics", "Não confirmado"),
    ("Desemprego americano", "≥ 6,5% com queda da participação de 25-54", "trimestral", "BLS Employment Situation", "Não confirmado"),
    ("Crescimento real do PIB americano", "≥ 6% ao ano por dois anos", "anual", "BEA", "Não confirmado"),
    ("Participação do trabalho na renda", "queda ≥ 5 pontos em quatro anos", "anual", "BEA/BLS", "Não confirmado"),
    ("Transferência universal em lei", "aprovação em algum país do G7", "2032", "legislação nacional", "Não confirmado"),
    ("Brasil: emprego formal industrial", "queda ≥ 10% em dois anos", "anual", "Caged/IBGE", "Não confirmado"),
    ("Brasil: informalidade", "acima de 45% dos ocupados", "anual", "PNAD Contínua", "Não confirmado"),
]

FONTES = {
    "Fonte primária": [
        ("Reel de @brmetaverso (29/12/2026, 3min54s)", "https://www.instagram.com/reel/DhjEc5Wiyd9/"),
        ("Documentário End State 2030 (Christian Eaves, 2026)", "https://www.youtube.com/watch?v=cgYHjA0GwUU"),
        ("Site do livro e tese completa", "https://endstate2030book.com"),
        ("Perfil e biografia do autor", "https://davidscottpatterson.com"),
    ],
    "Capacidade e economia da IA": [
        ("METR — Measuring AI Ability to Complete Long Software Tasks", "https://metr.org"),
        ("Acemoglu, The Simple Macroeconomics of AI (NBER WP 32487, 2024)", "https://www.nber.org/papers/w32487"),
        ("Karger, Kuusela et al., Forecasting the Economic Effects of AI (Fed de Chicago, 2026)", "https://www.chicagofed.org"),
        ("Brynjolfsson, Chandar e Chen, Canaries in the Coal Mine? (Stanford Digital Economy Lab, 2026)", "https://digitaleconomy.stanford.edu"),
        ("FMI, Gen-AI: Artificial Intelligence and the Future of Work", "https://www.imf.org"),
        ("OIT, WP 140 (2025) — índice ocupacional de exposição", "https://www.ilo.org"),
        ("Epoch AI, AI and explosive growth redux (2025)", "https://epoch.ai"),
    ],
    "Robótica": [
        ("IFR, World Robotics 2026", "https://ifr.org/worldrobotics"),
        ("Counterpoint Research — instalações de humanoides em 2025", "https://www.counterpointresearch.com"),
        ("McKinsey, China's humanoid robot edge (jun/2026)", "https://www.mckinsey.com"),
    ],
    "Energia": [
        ("IEA, Energy and AI (2025)", "https://www.iea.org"),
        ("IEA, Electricity 2026", "https://www.iea.org"),
    ],
    "Dados econômicos": [
        ("BLS, Employment Situation (nov/2026)", "https://www.bls.gov"),
        ("FRED/BEA — PIB, massa de salários e consumo", "https://fred.stlouisfed.org"),
        ("IBGE, PNAD Contínua e Contas Nacionais Trimestrais", "https://www.ibge.gov.br"),
        ("LCA 4Intelligence / OIT — exposição do emprego brasileiro", "https://www.valorinternational.com.br"),
        ("BEN/EPE 2026 e OLACDE 2026", "https://www.epe.gov.br"),
    ],
    "Fiscal e política": [
        ("Reforma tributária: cronograma CBS/IBS e decisão do STF de 21/12/2026", "https://www.gov.br/fazenda"),
        ("Plano Brasileiro de Inteligência Artificial (MCTI)", "https://www.gov.br/mcti"),
        ("Lei 10.835/2004 — renda básica de cidadania", "https://www.planalto.gov.br"),
        ("Jones e Marinescu — transferências universais no Alasca (AEJ: Policy)", "https://www.aeaweb.org"),
        ("Experimento finlandês de renda básica (2017-2018)", "https://www.utupub.fi"),
    ],
}


def card(title, body, kicker=None):
    k = f'<div class="tag">{kicker}</div>' if kicker else ""
    st.markdown(
        f'<div class="card">{k}<h4>{title}</h4><p>{body}</p></div>',
        unsafe_allow_html=True,
    )


def load_atualizacoes():
    base = os.path.dirname(__file__)
    for rel in ("data/atualizacoes.json", "atualizacoes.json"):
        try:
            with open(os.path.join(base, rel), "r", encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError):
            continue
    return []


# --------------------------------------------------------------------------- hero
st.markdown(
    """
<div class="hero">
  <div class="kicker">Análise independente · atualizada todo dia 28</div>
  <h1>End State 2030:<br>10x em quatro anos?</h1>
  <p>Um vídeo de quatro minutos afirma que a IA será melhor que humanos em todo trabalho até 2028,
  que a economia vai multiplicar por dez em quatro anos e que o desemprego permanente vem em seguida.
  Aqui a tese é decomposta, cada número é refeito, a evidência publicada é reunida e modelos preditivos
  projetam o mundo e o Brasil até 2036.</p>
</div>
""",
    unsafe_allow_html=True,
)

st.write("")
cols = st.columns(5)
for col, (n, l) in zip(cols, KPI):
    with col:
        st.markdown(f'<div class="kpi"><div class="n">{n}</div><div class="l">{l}</div></div>', unsafe_allow_html=True)

st.write("")
st.markdown(
    '<div class="verdict"><b>Veredito em uma frase.</b> Patterson acerta o mecanismo — a IA substitui tarefas, '
    "o capital captura o ganho, a distribuição vira problema político — e erra a física, o prazo e a magnitude "
    "por uma ordem de grandeza: a economia mundial deve crescer cerca de 30% até 2036, não 900% até 2030.</div>",
    unsafe_allow_html=True,
)

st.write("")
tabs = st.tabs([
    "A tese",
    "Evidências",
    "As contas",
    "Modelos",
    "Cenários",
    "Brasil",
    "Mundo",
    "Falsificação",
    "Fontes",
    "Atualizações",
])

# --------------------------------------------------------------------------- a tese
with tabs[0]:
    st.subheader("O que o vídeo diz, e de onde ele vem")
    st.markdown(
        "O trecho que circula é um recorte de 3min54s do documentário **End State 2030** (28 minutos, direção de "
        "Christian Eaves, lançado em 15/12/2026), construído sobre o livro homônimo do canadense **David Scott Patterson**. "
        "No vídeo, o próprio Patterson narra um gráfico que chama de *The Great Economic Divergence*. O trecho circula em "
        "redes sociais desde o fim de dezembro de 2026."
    )
    st.markdown(
        "Patterson não é economista nem pesquisador de IA. Apresenta-se como futurista e criador da \"teoria do End State\": "
        "a ideia de que o desenvolvimento tecnológico chega ao fim por volta de 2030 e que, a partir daí, a civilização entra "
        "em um estado estável de abundância. Isso não desqualifica a tese — ideias assim costumam antecipar debates que a "
        "pesquisa formal demora a enfrentar — mas muda o que se pode exigir dela. É por isso que cada afirmação é testada "
        "separadamente."
    )

    st.markdown("#### As oito afirmações, com prazo e natureza")
    df = pd.DataFrame(AFIRMACOES, columns=["#", "Afirmação", "Prazo", "Natureza"])
    st.dataframe(df, hide_index=True, width="stretch")

    st.markdown("#### O que a tese acerta")
    a1, a2 = st.columns(2)
    with a1:
        card("O mecanismo", "A IA substitui tarefas, e isso reduz a demanda por trabalho humano nessas tarefas. Não é especulação: os dados de emprego jovem em ocupações expostas já mostram 19% de gap relativo nos EUA.")
        card("A arquitetura fiscal", "Tributar o que as empresas deixam de pagar em salários e devolver como renda é coerente com o fluxo circular da economia. O erro é de magnitude e de sequência, não de lógica.")
    with a2:
        card("A captura do ganho pelo capital", "A IA tende a ampliar a distância entre renda do capital e renda do trabalho mesmo quando não reduz o emprego. A distribuição do ganho é problema político antes de ser econômico.")
        card("A pergunta sobre propósito", "Perda de emprego não é só perda de renda, é perda de estrutura de sentido. Isso costuma ficar fora dos modelos econômicos, e é onde a tese toca algo real.")

    st.markdown("#### Onde a tese quebra")
    for t, b in [
        ("Confunde capacidade com produção", "Um modelo capaz de executar uma tarefa não é uma fábrica capaz de entregá-la em escala, com confiabilidade, responsabilidade legal e integração. É o mesmo erro de quem confundiu o motor a vapor com a industrialização completa."),
        ("Ignora a física", "78% ao ano por quatro anos exige multiplicar energia, cadeia industrial e infraestrutura por dez. Nenhuma das três se move nessa velocidade, e a restrição de rede já está atrasando data centers hoje."),
        ("Trata exposição como desemprego", "A maior parte dos empregos expostos é complementada, não substituída. Confundir as duas coisas transforma 25% de exposição em 25% de desemprego, o que os dados não sustentam."),
        ("Assume realocação zero", "A tese diz que \"novos empregos também serão feitos por IA\", o que é uma hipótese, não uma lei."),
        ("Não tem modelo de política", "A transição descrita exige um Estado que tribute, arrecade e transfira em dois anos. A alíquota necessária é de 60% a 96% sobre o consumo."),
    ]:
        st.markdown(f"**{t}.** {b}")

# --------------------------------------------------------------------------- evidências
with tabs[1]:
    st.subheader("O que já existe de evidência")
    st.caption("Regra do documento: separar o que foi medido do que foi previsto.")
    for tema, itens in EVIDENCIAS.items():
        st.markdown(f"#### {tema}")
        for titulo, texto in itens:
            st.markdown(f"- **{titulo}.** {texto}")

# --------------------------------------------------------------------------- as contas
with tabs[2]:
    st.subheader("A matemática: cada número, verificado")
    st.markdown(
        "Esta seção refaz as contas da tese com dados de 2026. O resultado é mais interessante do que \"certo ou errado\": "
        "algumas contas de Patterson fecham, e é justamente aí que o argumento fica perigoso. O que não fecha são as premissas "
        "físicas que sustentam essas contas."
    )

    st.markdown("#### 1. \"A produção cresce ao menos 10 vezes em quatro anos\"")
    st.markdown(
        "Multiplicar o PIB por dez em quatro anos exige **77,8% de crescimento ao ano**. Para comparar: a economia mundial cresceu "
        "cerca de 3% ao ano entre 2000 e 2025; a China, no período mais acelerado (1990-2010), cerca de 10% ao ano. Nenhuma "
        "economia grande sustentou 10% ao ano por mais de três décadas. Salto anual de 50% ou mais existe, mas é rebote de "
        "colapso: a Líbia cresceu cerca de 104% em 2012, depois de cair 62% em 2011 (FMI), e não repetiu isso nos anos seguintes. "
        "O ponto não é o recorde de um ano isolado: é a média sustentada por quatro anos — e aí a comparação relevante é com o "
        "mundo, que cresce ~3% ao ano."
    )
    c1, c2 = st.columns([1, 1])
    with c1:
        g = st.slider("Crescimento anual (% ao ano)", 0.5, 12.0, 3.0, 0.1)
        anos = math.log(10) / math.log(1 + g / 100)
        st.metric("Anos para multiplicar a economia por 10", f"{anos:.0f} anos" if anos < 200 else "séculos")
        st.caption("A tese diz que isso acontece em 4 anos. No ritmo histórico de 3% ao ano, levaria mais de sete décadas.")

    st.markdown("#### 2. \"8x por robô\": a conta fecha, a premissa não")
    st.markdown(
        "Quatro vezes mais horas semanais (160 h contra 40 h) vezes duas vezes mais produção por hora, igual a oito vezes. "
        "Com 1.900 horas anuais por trabalhador, um robô nessas condições equivale a 8,8 trabalhadores. A conta está "
        "internamente correta. O problema é o que ela exige: **160 horas por semana é 95,2% de disponibilidade** (160/168), "
        "sobrando oito horas semanais para recarga, manutenção e paradas. A autonomia publicada em campo vai de 90 minutos "
        "a cinco horas por carga."
    )
    with c2:
        horas = st.slider("Horas de operação por semana", 40, 168, 96, 1)
        prod = st.slider("Produtividade por hora (x humano)", 0.6, 2.5, 1.5, 0.1)
        equiv = (horas * 52 / 1900) * prod
        st.metric("Equivalente a quantos trabalhadores", f"{equiv:.1f}")
        st.caption("Turno duplo realista com 85% de disponibilidade: 2,8. Turno único: 1,05. A tese depende de 8,8.")

    st.markdown("#### 3. \"10 milhões de robôs igualam o trabalho físico dos EUA\"")
    st.markdown(
        "Aqui há uma surpresa: a conta de Patterson está na ordem de grandeza certa, se as premissas de 8x valerem. "
        "Estimando o trabalho físico americano em cerca de 40% do emprego (~65 milhões de pessoas, 124 bilhões de horas por ano), "
        "são necessários ~7,4 milhões de robôs a 8x. Para o mundo, ~175 milhões, contra os 250 milhões citados. "
        "**O que não fecha é o caminho até esse estoque:** com premissas realistas de operação, os mesmos 124 bilhões de horas "
        "exigiriam de 41 a 62 milhões de robôs. E chegar a 10 milhões em 2030, partindo de 7.000 unidades em 2025, exigiria "
        "crescer **327% ao ano** por cinco anos seguidos."
    )

    st.markdown("#### 4. Energia: a restrição que ninguém citou no vídeo")
    st.markdown(
        "Dez vezes mais PIB, mantida a intensidade energética, exige dez vezes mais eletricidade: cerca de **297 mil TWh por ano** "
        "contra os 29,7 mil TWh de 2025. Isso significa adicionar 66,8 mil TWh por ano durante quatro anos, cerca de **61 vezes "
        "o maior acréscimo anual já registrado fora de anos de rebote pós-recessão (cerca de 1.100 TWh em 2024)**. Mesmo com uma revolução de eficiência, a ordem de grandeza não muda — e o setor "
        "que mais cresce já enfrenta filas de conexão, turbinas com prazo de entrega de anos e restrições locais."
    )

    st.markdown("#### 5. A conta fiscal da renda universal")
    st.markdown(
        "A proposta de Patterson é trocar a folha de pagamento por um imposto sobre vendas que devolve o valor como renda universal. "
        "A lógica é elegante e o número é brutal."
    )
    fiscal = pd.DataFrame(
        [
            ["Estados Unidos", "US$ 21,8 tri/ano", "96% de todo o consumo", "60% (70% com 15% de evasão)"],
            ["Brasil", "R$ 7,15 tri/ano (52% do PIB)", "82% do consumo das famílias", "54% (78% com 30% de evasão)"],
        ],
        columns=["País", "Custo de pagar o salário médio a todos os adultos", "Comparação", "Alíquota sobre consumo necessária"],
    )
    st.dataframe(fiscal, hide_index=True, width="stretch")
    st.markdown(
        "**O que a conta revela de útil:** a crítica fácil é \"impossível\". A leitura melhor é que existe uma sequência viável — "
        "pagar apenas aos desempregados é barato (no Brasil, 5,5 milhões de pessoas a R\$ 3.843 por mês custariam R\$ 253 bilhões "
        "por ano, cerca de 2% do PIB). O custo explode quando o benefício se universaliza. A parte da tese que sobrevive é a "
        "arquitetura, não a magnitude."
    )

# --------------------------------------------------------------------------- modelos
with tabs[3]:
    st.subheader("Os modelos: o que eles dizem")
    st.markdown(
        "Quatro modelos auditáveis, mais um Monte Carlo de 40 mil sorteios. Eles não têm a pretensão de prever o futuro: servem "
        "para mostrar o que cada conjunto de premissas implica, e onde estão os pontos de ruptura. Código, premissas e resultados "
        "são reproduzíveis."
    )

    st.markdown("#### Automação por tarefa (Hulten / Acemoglu)")
    m1 = pd.DataFrame(
        [
            ["Conservador", "5%", "20%", "1,0%"],
            ["Central", "15%", "25%", "3,75%"],
            ["Rápido", "40%", "40%", "16%"],
            ["Acemoglu (publicado, 10 anos)", "—", "—", "0,66%"],
        ],
        columns=["Cenário", "Tarefas automatizadas", "Economia de custo por tarefa", "Ganho de nível na produção"],
    )
    st.dataframe(m1, hide_index=True, width="stretch")
    st.caption("Mesmo o cenário rápido produz 16% de ganho de nível em dez anos, não 900% em quatro anos.")

    st.markdown("#### Difusão de robôs humanoides")
    st.markdown(
        "Um modelo logístico calibrado nas 7.000 unidades de 2025, com crescimento inicial de 250% ao ano, produz um estoque "
        "mundial mediano de **1,7 milhão de robôs em 2030 e 3,0 milhões em 2036**. Convertidos em horas de trabalho, isso "
        "representa cerca de **7,7 milhões de trabalhadores equivalentes em 2036, ou ~0,5% da força de trabalho mundial**. "
        "Não é desprezível — é transformador em nichos como logística e montagem — e está a duas ordens de grandeza da "
        "substituição total."
    )

    st.markdown("#### Monte Carlo: 40 mil simulações")
    mc = pd.DataFrame(
        [
            ["Multiplicador do PIB mundial em 2030", "1,06", "1,13", "1,21"],
            ["Multiplicador do PIB mundial em 2036", "1,14", "1,31", "1,54"],
            ["Desemprego nos EUA em 2030", "4,3%", "6,2%", "12,2%"],
            ["Desemprego nos EUA em 2036", "4,2%", "5,6%", "10,7%"],
            ["Robôs humanoides em operação em 2036", "—", "3,0 milhões", "—"],
        ],
        columns=["Indicador", "Percentil 5", "Mediana", "Percentil 95"],
    )
    st.dataframe(mc, hide_index=True, width="stretch")

    st.markdown("#### Probabilidades simuladas")
    prob = [
        ("0,0%", "PIB mundial 10x até 2030"),
        ("0,17%", "desemprego americano acima de 20% em 2030"),
        ("0,0%", "a tese completa (10x e desemprego acima de 20%)"),
        ("0,003%", "PIB mundial 2x até 2036"),
        ("6,8%", "desemprego americano acima de 10% em 2036"),
    ]
    pcols = st.columns(5)
    for col, (n, l) in zip(pcols, prob):
        with col:
            st.markdown(f'<div class="kpi"><div class="n">{n}</div><div class="l">{l}</div></div>', unsafe_allow_html=True)
    st.caption("Premissas completas e código nos documentos de reprodutibilidade.")

    st.markdown("#### O que as três análises divergem")
    div = pd.DataFrame(
        [
            ["Probabilidade da tese completa", "0,0%", "~0%", "<0,1%"],
            ["PIB mundial em 2036 (2026 = 1)", "1,31x", "1,63x", "1,40x"],
            ["Desemprego em massa até 2030", "3%", "~13%", "1%"],
            ["IA melhor que o humano mediano", "2034 (2031-2039)", "2032 (2028-2040)", "2032 (2029-2039)"],
            ["Cenários (lenta / aceleração / estrutural / ruptura)", "35/40/22/3", "50/35/13/2", "45/35/17/3"],
        ],
        columns=["Questão", "Este estudo", "GPT", "Claude"],
    )
    st.dataframe(div, hide_index=True, width="stretch")
    st.markdown(
        "As três convergem na direção e divergem na magnitude. O GPT é o mais pessimista sobre emprego e o mais otimista sobre PIB; "
        "o Claude é o mais conservador nos dois. A distância entre 1,31x e 1,63x é a distância entre \"a IA é uma boa tecnologia "
        "de propósito geral\" e \"a IA é a maior revolução industrial da história\". Nenhuma das três chega perto de 10x em 2030."
    )

# --------------------------------------------------------------------------- cenários
with tabs[4]:
    st.subheader("Cenários 2026-2036")
    st.caption("Probabilidades são julgamento calibrado, não medição: servem para tornar as apostas explícitas e permitir revisão quando os marcadores aparecerem.")
    cols = st.columns(4)
    for col, c in zip(cols, CENARIOS):
        with col:
            st.markdown(
                f'<div class="kpi"><div class="n">{c["prob"]}</div><div class="l"><b>{c["nome"]}</b><br>'
                f'PIB 2036: {c["pib"]}<br>Desemprego EUA: {c["desemprego"]}<br>{c["marca"]}</div></div>',
                unsafe_allow_html=True,
            )
    st.write("")
    escolha = st.selectbox("Ver um cenário em detalhe", [c["nome"] for c in CENARIOS])
    sel = next(c for c in CENARIOS if c["nome"] == escolha)
    st.markdown(f"#### {sel['nome']} — {sel['prob']}")
    st.markdown(sel["texto"])
    st.markdown(f"**No Brasil.** {sel['brasil']}")
    st.markdown(f"**Marcadores.** {sel['marcadores']}")

    st.markdown("#### A tabela completa")
    tab = pd.DataFrame(
        [[c["nome"], c["prob"], c["pib"], c["desemprego"], c["marca"]] for c in CENARIOS],
        columns=["Cenário", "Probabilidade", "PIB mundial 2036", "Desemprego EUA", "Marca do período"],
    )
    st.dataframe(tab, hide_index=True, width="stretch")

# --------------------------------------------------------------------------- brasil
with tabs[5]:
    st.subheader("O Brasil em detalhe")
    st.markdown(
        "O Brasil entra nesse debate em uma posição incomum: mercado de trabalho aquecido, exposição alta, informalidade enorme "
        "e uma vantagem energética que poucos países têm. Cada uma dessas características muda o efeito da IA."
    )
    st.dataframe(pd.DataFrame(BRASIL, columns=["Indicador", "Valor", "Fonte"]), hide_index=True, width="stretch")

    st.markdown("#### O que a estrutura brasileira muda")
    st.markdown(
        "- **A informalidade é amortecedor e armadilha.** Quase 39 milhões de trabalhadores estão fora da rede de proteção. "
        "Parte do deslocamento vira subocupação e queda de renda, não desemprego medido — o desemprego oficial pode seguir baixo "
        "enquanto a qualidade do emprego piora.\n"
        "- **A energia é a vantagem competitiva.** Com 86,8% de renováveis na matriz elétrica, o Brasil é um dos poucos lugares "
        "onde expandir data centers não colide com metas climáticas. A restrição não é a fonte, é a rede.\n"
        "- **A reforma tributária chega na hora certa, por outro motivo.** A transição para CBS e IBS começa em março de 2027 e se "
        "completa em 2033, criando pela primeira vez um imposto sobre consumo de base ampla e não cumulativo — exatamente o "
        "instrumento que qualquer proposta de renda universal precisaria."
    )

    st.markdown("#### O que o Brasil deveria fazer, independentemente do cenário")
    for n, t in [
        ("Rede elétrica como política de IA", "Leilões de transmissão, conexão acelerada e critérios claros para data centers valem mais, no curto prazo, do que qualquer programa de IA."),
        ("Reconversão com foco em quem já está na informalidade", "Programas desenhados para trabalhadores formais não alcançam 39 milhões de pessoas."),
        ("Educação técnica, não só superior", "O gargalo imediato é gente capaz de operar, manter e integrar sistemas, não de treinar modelos."),
        ("Soberania de dados e idioma", "Modelos e avaliações em português, com dados brasileiros, para não importar vieses ocupacionais de economias diferentes."),
        ("Preparar a arquitetura fiscal da renda", "Um fundo de estabilização de renda ligado à arrecadação do novo IVA seria a peça que falta."),
    ]:
        st.markdown(f"**{n}.** {t}")

# --------------------------------------------------------------------------- mundo
with tabs[6]:
    st.subheader("Geopolítica e natureza")
    st.markdown("#### A dimensão geopolítica")
    st.markdown(
        "A tese de Patterson é silenciosa sobre poder, e é onde ela mais perde. Se a produção se torna computacional, o poder migra "
        "para quem controla três coisas: **chips avançados, energia barata e cadeia de robótica**. Em 2026 os EUA apertaram o controle "
        "de exportação de semicondutores; a China detém cerca de 90% dos ímãs permanentes usados em motores elétricos e 40% da "
        "capacidade em rolamentos e sensores de precisão. Nenhum dos dois lados tem a cadeia inteira."
    )
    st.markdown(
        "Isso produz um mundo mais fragmentado, não um mundo convergente de concorrência perfeita como o livro imagina. A previsão "
        "mais provável não é o fim do lucro por competição entre IAs idênticas: é a formação de **oligopólios regionais protegidos por "
        "Estado**, com padrões técnicos incompatíveis e acesso desigual a capacidade computacional. Para o Brasil, a dependência de "
        "plataformas estrangeiras não diminui com o tempo: ela se aprofunda."
    )
    st.markdown("#### A dimensão natural")
    st.markdown(
        "Mesmo o crescimento modesto dos cenários A e B tem custo ambiental mensurável: as emissões dos data centers devem passar de "
        "180 milhões de toneladas hoje para cerca de **300 milhões em 2035** no cenário-base da IEA, chegando a 500 milhões no acelerado. "
        "Há também a dimensão física: água para refrigeração, uso de solo para parques solares e eólicos, e minerais críticos — a demanda "
        "por gálio para data centers pode passar de 10% da oferta atual em 2030. O Brasil entra aqui com vantagem dupla (energia limpa "
        "e reservas minerais) e com um risco claro: a reprimarização da pauta de exportação em um mundo que paga cada vez mais por "
        "processamento e cada vez menos por commodity."
    )

# --------------------------------------------------------------------------- falsificação
with tabs[7]:
    st.subheader("Teste de falsificação: o que observar, e quando")
    st.markdown(
        "Uma tese que não pode ser falsificada não é uma tese. Estes são os indicadores que decidem, com limiares e datas. "
        "**Se três ou mais se confirmarem até 2029, Patterson estava adiantado; se nenhum se confirmar, a tese está refutada nos "
        "próprios termos dele.**"
    )
    st.dataframe(
        pd.DataFrame(MARCADORES, columns=["Indicador", "Limiar que confirma a tese", "Data de checagem", "Onde verificar", "Status"]),
        hide_index=True,
        width="stretch",
    )
    st.caption("Status atualizado a cada edição mensal. Na edição de dez/2026, nenhum marcador confirmado.")

    st.markdown("#### A projeção datada")
    proj = pd.DataFrame(
        [
            ["Quando a IA é melhor que um humano mediano na maioria das tarefas de um emprego típico", "2034", "2031-2039"],
            ["Desemprego permanente em massa até 2030", "3% de probabilidade", "risco real: desemprego jovem e subocupação"],
            ["Multiplicador do PIB mundial em 2036", "1,3x", "1,14-1,55"],
            ["Renda universal igual ao salário médio para todos os adultos", "10% até 2036", "mais provável: transferências focalizadas e dividendos parciais"],
        ],
        columns=["Questão", "Projeção", "Intervalo e raciocínio"],
    )
    st.dataframe(proj, hide_index=True, width="stretch")

# --------------------------------------------------------------------------- fontes
with tabs[8]:
    st.subheader("Fontes")
    st.caption("Todas consultadas em 29 de dezembro de 2026. Onde o dado é cálculo próprio, a base de cálculo está indicada no texto.")
    for grupo, itens in FONTES.items():
        st.markdown(f"#### {grupo}")
        for titulo, url in itens:
            st.markdown(f"- [{titulo}]({url})")

    st.markdown("#### Documentos e reprodutibilidade")
    st.markdown(
        "- Análise completa, 23 páginas, com tabelas e fontes: [PDF no Drive](https://drive.google.com/file/d/1aL5BMHEDHsY3pvvf103VYr1UrN8HZ6a_/view)\n"
        "- Relatório completo do GPT (43 páginas): [PDF](https://drive.google.com/file/d/1oVRklNGXPXBTvUn9nfYw0o8Y_54-yW8X/view)\n"
        "- Relatório do Claude: [PDF](https://drive.google.com/file/d/1w-cGj-KJeAMjoXDqK4KjaCTScSkowwm5/view)\n"
        "- Modelos, premissas e código: [zip](https://drive.google.com/file/d/1AyG4W9UuVKZJfYRC9l6id5GiUJ5BdwQ5/view)"
    )

# --------------------------------------------------------------------------- atualizações
with tabs[9]:
    st.subheader("Atualizações mensais")
    st.markdown(
        "Esta página é revisada todo dia 28: os marcadores de falsificação são checados nas fontes originais, as probabilidades "
        "dos quatro cenários são reavaliadas e as projeções são ajustadas. **Se nada se mover, a edição registra isso em vez de "
        "inventar mudança.** Próxima edição: 28/01/2027."
    )
    regs = load_atualizacoes()
    if not regs:
        st.info("Primeira edição em preparação (baseline de 29/12/2026).")
    for r in regs:
        with st.container():
            st.markdown(f"#### {r.get('mes', '')}")
            st.caption(r.get("data", ""))
            c1, c2, c3 = st.columns(3)
            c1.metric("PIB mundial 2036", r.get("pib_2036", "—"))
            c2.metric("Desemprego EUA 2030", r.get("desemprego_eua_2030", "—"))
            c3.metric("Prob. da tese", r.get("prob_tese", "—"))
            st.markdown(f"**Marcadores.** {r.get('marcadores', '—')}")
            st.markdown(f"**Mudança de rota.** {r.get('rota', '—')}")
            if r.get("fontes"):
                st.markdown(f"**Fontes novas.** {r['fontes']}")

st.write("")
st.markdown(
    '<div class="small">Análise independente produzida a partir de fontes públicas, com modelos reproduzíveis. '
    "Probabilidades são julgamento calibrado, não medição. Nenhum dado pessoal é publicado nesta página. "
    "Conteúdo revisado em 29/12/2026.</div>",
    unsafe_allow_html=True,
)
