#!/usr/bin/env python3
"""Gera o rascunho do site da Bruna Almeida em ./dist (HTML estático).
Edite os textos aqui e rode: python3 build.py
"""
import json, os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "dist")

# PLACEHOLDER: domínio definitivo ainda não existe. Trocar quando comprar.
DOMAIN = "https://www.psicologabrunaalmeida.com.br"
NOINDEX = True  # rascunho: não deixar o Google indexar o preview

WA_NUM = "5553984477345"
WA_TXT = "Ol%C3%A1%2C%20Bruna!%20Vim%20pelo%20site%20e%20gostaria%20de%20agendar%20uma%20consulta."
WA = f"https://wa.me/{WA_NUM}?text={WA_TXT}"
TEL_FMT = "(53) 98447-7345"
ADDR = "Rua Zalony, 160, Edifício Le Grand, Centro, Rio Grande/RS, CEP 96200-070"
MAPS_Q = "Rua+Zalony+160+Centro+Rio+Grande+RS"
DOCTORALIA = "https://www.doctoralia.com.br/bruna-almeida/psicologo/rio-grande"
INSTAGRAM = "https://www.instagram.com/psibrunaalmeida/"

def ph(t):
    return f'<em class="ph">[{t}]</em>'

WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16 3C8.8 3 3 8.7 3 15.8c0 2.5.7 4.9 2 7L3 29l6.4-2c2 1.1 4.3 1.7 6.6 1.7 7.2 0 13-5.7 13-12.8C29 8.7 23.2 3 16 3zm0 23.4c-2.1 0-4.1-.6-5.9-1.6l-.4-.3-3.8 1.2 1.2-3.7-.3-.4c-1.2-1.8-1.8-3.8-1.8-5.9C5 9.9 9.9 5.2 16 5.2s11 4.7 11 10.6-4.9 10.6-11 10.6zm6-7.9c-.3-.2-2-1-2.3-1.1-.3-.1-.5-.2-.8.2-.2.3-.9 1.1-1.1 1.3-.2.2-.4.3-.7.1-.3-.2-1.4-.5-2.7-1.7-1-.9-1.7-2-1.9-2.3-.2-.3 0-.5.2-.7l.5-.6c.2-.2.2-.3.3-.6.1-.2 0-.4 0-.6-.1-.2-.8-1.8-1-2.5-.3-.7-.5-.6-.8-.6h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.7s1.2 3.1 1.4 3.4c.2.2 2.4 3.6 5.8 5 .8.3 1.4.5 1.9.7.8.3 1.5.2 2.1.1.6-.1 2-.8 2.2-1.6.3-.8.3-1.4.2-1.6-.1-.1-.3-.2-.6-.3z"/></svg>'

def wa_btn(label="Agendar pelo WhatsApp", extra=""):
    return f'<a class="btn btn-wa {extra}" href="{WA}" target="_blank" rel="noopener">{WA_SVG}{label}</a>'

NAV = [
    ("/", "Início"),
    ("/terapia-act-rio-grande", "Terapia ACT"),
    ("/ansiedade-depressao-rio-grande", "O que eu atendo"),
    ("/atendimento-online", "Online e presencial"),
    ("/ipe-saude", "IPE Saúde"),
]

def schema_business():
    return {
        "@context": "https://schema.org",
        "@type": ["MedicalBusiness", "LocalBusiness"],
        "@id": DOMAIN + "/#consultorio",
        "name": "Bruna Almeida – Psicóloga em Rio Grande",
        "description": "Psicóloga clínica em Rio Grande/RS. Terapia comportamental e Terapia de Aceitação e Compromisso (ACT) para adultos, presencial e online. Aceita IPE Saúde.",
        "url": DOMAIN + "/",
        "telephone": "+55-53-98447-7345",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Rua Zalony, 160 – Edifício Le Grand",
            "addressLocality": "Rio Grande",
            "addressRegion": "RS",
            "postalCode": "96200-070",
            "addressCountry": "BR",
        },
        "areaServed": [
            {"@type": "City", "name": "Rio Grande"},
            {"@type": "Place", "name": "Cassino"},
            {"@type": "City", "name": "São José do Norte"},
            {"@type": "State", "name": "Rio Grande do Sul"},
        ],
        "paymentAccepted": "Dinheiro, PIX, Transferência bancária, IPE Saúde",
        "knowsLanguage": "pt-BR",
        "sameAs": [DOCTORALIA, INSTAGRAM],
        "founder": {"@id": DOMAIN + "/#bruna"},
        # PLACEHOLDER: openingHoursSpecification, image, geo — aguardando respostas
    }

def schema_person():
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": DOMAIN + "/#bruna",
        "name": "Bruna Almeida",
        "jobTitle": "Psicóloga clínica",
        "worksFor": {"@id": DOMAIN + "/#consultorio"},
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "Universidade Federal do Rio Grande (FURG)"},
            {"@type": "CollegeOrUniversity", "name": "Universidade Federal de Pelotas (UFPel)"},
        ],
        "hasCredential": {
            "@type": "EducationalOccupationalCredential",
            "credentialCategory": "Registro profissional",
            "name": "CRP 07/24504",
            "recognizedBy": {"@type": "Organization", "name": "Conselho Regional de Psicologia do RS (CRP-07)"},
        },
        "knowsAbout": ["Terapia de Aceitação e Compromisso (ACT)", "Análise do comportamento", "Psicoterapia Analítica Funcional (FAP)", "Mindfulness", "Ansiedade", "Depressão"],
        "sameAs": [DOCTORALIA, INSTAGRAM],
    }

def schema_faq(faqs):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faqs
        ],
    }

def schema_crumbs(path, name):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": DOMAIN + path},
        ],
    }

def faq_html(faqs):
    fix = lambda a: re.sub(r"\[([^\]]+)\]", lambda m: ph(m.group(1)), a)
    return "\n".join(f"<details><summary>{q}</summary><p>{fix(a)}</p></details>" for q, a in faqs)

def cta_band(title="Vamos conversar?", text="Agende sua primeira consulta, presencial no Centro de Rio Grande ou online."):
    return f'''
<section class="block" style="padding-top:0"><div class="wrap">
  <div class="cta-band">
    <div><h2>{title}</h2><p>{text}</p></div>
    {wa_btn()}
  </div>
</div></section>'''

CUR = ' aria-current="page"'
REVEAL_JS = "<script>(function(){if(!('IntersectionObserver' in window))return;var els=document.querySelectorAll('section.block .wrap');var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});els.forEach(function(el){el.classList.add('reveal');io.observe(el)})})();</script>"

def page(path, title, desc, body, schemas, crumb=None):
    canonical = DOMAIN + (path if path != "/" else "/")
    nav = "".join(
        f'<a href="{href}"{CUR if href == path else ""}>{label}</a>' for href, label in NAV
    )
    if crumb:
        schemas = schemas + [schema_crumbs(path, crumb)]
    ld = "\n".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas
    )
    robots = '<meta name="robots" content="noindex, nofollow">' if NOINDEX else '<meta name="robots" content="index, follow">'
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta name="geo.region" content="BR-RS">
<meta name="geo.placename" content="Rio Grande">
<meta name="theme-color" content="#12211f">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,700;1,400&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
{ld}
</head>
<body>
<div class="draft">Rascunho para aprovação. Trechos <em class="ph">[marcados assim]</em> aguardam informações da Bruna.</div>
<header class="site"><div class="wrap">
  <a class="brand" href="/"><strong>Bruna Almeida</strong><span>Psicóloga · CRP 07/24504</span></a>
  <button class="menu-btn" aria-expanded="false" aria-controls="menu" onclick="var n=document.getElementById('menu');var o=n.classList.toggle('open');this.setAttribute('aria-expanded',o)">Menu</button>
  <nav class="main" id="menu">{nav}{wa_btn("Agendar", "btn-sm")}</nav>
</div></header>
<main>
{body}
</main>
<footer class="site"><div class="wrap">
  <div class="cols">
    <div>
      <div class="fbrand">Bruna Almeida</div><h4>Psicóloga em Rio Grande/RS</h4>
      <p>Terapia comportamental e ACT para adultos.<br>CRP 07/24504</p>
      <p>{ADDR}</p>
    </div>
    <div>
      <h4>Páginas</h4>
      <ul>{"".join(f'<li><a href="{h}">{l}</a></li>' for h, l in NAV)}</ul>
    </div>
    <div>
      <h4>Contato</h4>
      <ul>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp {TEL_FMT}</a></li>
        <li><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram @psibrunaalmeida</a></li>
        <li><a href="{DOCTORALIA}" target="_blank" rel="noopener">Perfil no Doctoralia</a></li>
        <li>Horários: {ph("dias e horários de atendimento")}</li>
      </ul>
    </div>
  </div>
  <div class="legal">
    Este site não oferece atendimento de urgência. Em situação de crise, ligue para o CVV (188, 24 horas, gratuito) ou procure o SAMU (192) ou a emergência mais próxima.
    <br>© 2026 Bruna Almeida · Psicóloga · CRP 07/24504
  </div>
</div></footer>
{REVEAL_JS}
<a class="wa-float" href="{WA}" target="_blank" rel="noopener" aria-label="Conversar no WhatsApp">{WA_SVG}</a>
</body>
</html>'''

# ---------------------------------------------------------------- páginas

HOME_FAQ = [
    ("Como funciona a primeira consulta?", "A primeira consulta é um momento para você contar o que está vivendo e o que espera da terapia. Conversamos sobre seus objetivos e sobre como o acompanhamento pode funcionar para você. Cada sessão dura cerca de 50 minutos."),
    ("Você atende pelo IPE Saúde?", "Sim. Atendo pelo IPE Saúde. Entre em contato pelo WhatsApp para confirmar como fica o agendamento pelo seu plano."),
    ("O atendimento online funciona tão bem quanto o presencial?", "Para a maioria das pessoas, sim. As sessões online seguem a mesma estrutura das presenciais, por vídeo, e são uma boa opção para quem tem rotina corrida ou mora fora de Rio Grande."),
    ("Qual a abordagem que você usa?", "Trabalho com terapia comportamental, com especialização em Terapia de Aceitação e Compromisso (ACT). Também uso mindfulness e tenho formação em Psicoterapia Analítica Funcional (FAP)."),
    ("Qual o valor da consulta?", "Os valores são informados pelo WhatsApp. Aceito dinheiro, PIX, transferência bancária e IPE Saúde."),
    ("Onde fica o consultório?", "No Edifício Le Grand, Rua Zalony, 160, Centro de Rio Grande/RS."),
]

home = f'''
<section class="hero"><div class="display" aria-hidden="true">PRESENÇA</div><div class="wrap">
  <div>
    <span class="eyebrow">Psicóloga em Rio Grande/RS · Presencial e online</span>
    <h1>Psicóloga em Rio Grande para adultos que querem viver com <em>mais leveza</em></h1>
    <p class="lead">Sou a Bruna Almeida, psicóloga clínica especializada em Terapia de Aceitação e Compromisso (ACT). Ajudo adultos a lidar com ansiedade, depressão e momentos difíceis, para que voltem a investir no que importa para eles.</p>
    <div class="ctas">{wa_btn()}<a class="btn btn-ghost" href="/terapia-act-rio-grande">Conhecer a terapia ACT</a></div>
    <ul class="badges">
      <li><b>5,0</b> ★ · 31 avaliações no Doctoralia</li>
      <li>Aceita <b>IPE Saúde</b></li>
      <li>CRP 07/24504</li>
    </ul>
  </div>
  <div class="portrait"><div class="ph-block">[Foto profissional da Bruna — retrato vertical, luz natural]</div></div>
</div></section>

<section class="block alt"><div class="wrap">
  <span class="eyebrow">Como posso ajudar</span>
  <h2>Terapia para o que <em>pesa</em> no dia a dia</h2>
  <p style="max-width:44em;color:var(--muted)">Atendo adultos em Rio Grande e região, no consultório no Centro ou por vídeo. Estes são alguns dos temas mais comuns na clínica:</p>
  <div class="grid-3" style="margin-top:28px">
    <div class="card"><h3>Ansiedade e pânico</h3><p>Preocupação constante, crises de pânico, agorafobia, medo que trava a rotina.</p><a class="more" href="/ansiedade-depressao-rio-grande#ansiedade">Saiba mais →</a></div>
    <div class="card"><h3>Depressão e humor</h3><p>Tristeza persistente, desânimo, distimia e alterações de humor.</p><a class="more" href="/ansiedade-depressao-rio-grande#depressao">Saiba mais →</a></div>
    <div class="card"><h3>Relações e habilidades sociais</h3><p>Fobia social, dificuldade de se expressar, conflitos nos relacionamentos.</p><a class="more" href="/ansiedade-depressao-rio-grande#relacoes">Saiba mais →</a></div>
    <div class="card"><h3>Estresse</h3><p>Sobrecarga, esgotamento e situações que parecem maiores do que você consegue dar conta.</p><a class="more" href="/ansiedade-depressao-rio-grande#estresse">Saiba mais →</a></div>
    <div class="card"><h3>TOC e pensamentos repetitivos</h3><p>Pensamentos que não saem da cabeça e rituais que tomam tempo e energia.</p><a class="more" href="/ansiedade-depressao-rio-grande#toc">Saiba mais →</a></div>
    <div class="card"><h3>Trauma e autolesão</h3><p>Acolhimento para quem passou por eventos difíceis (TEPT) ou se machuca para aliviar a dor.</p><a class="more" href="/ansiedade-depressao-rio-grande#trauma">Saiba mais →</a></div>
  </div>
</div></section>

<section class="block"><div class="wrap grid-2">
  <div>
    <span class="eyebrow">Minha abordagem</span>
    <h2>Terapia de Aceitação e Compromisso (ACT) em Rio Grande</h2>
    <p>A ACT é uma terapia comportamental contextual, com base em pesquisa científica. Em vez de travar uma luta contra pensamentos e emoções difíceis, você aprende a se relacionar com eles de outro jeito e a agir de acordo com aquilo que valoriza.</p>
    <p>Na prática, a terapia ajuda você a sair do piloto automático, entender o que mantém o sofrimento e dar passos concretos na direção da vida que quer construir.</p>
    <a class="btn btn-ghost" href="/terapia-act-rio-grande">Entender a ACT</a>
  </div>
  <div class="card">
    <h3>O que você leva da terapia</h3>
    <ul class="checks">
      <li>Mais clareza sobre o que você sente e por quê</li>
      <li>Formas práticas de lidar com ansiedade e pensamentos difíceis</li>
      <li>Atenção ao momento presente, com mindfulness</li>
      <li>Escolhas guiadas pelos seus valores, não pelo medo</li>
    </ul>
  </div>
</div></section>

<section class="block alt" id="sobre"><div class="wrap grid-2">
  <div class="ph-block" style="min-height:320px;display:flex;align-items:center;justify-content:center">[Foto da Bruna no consultório ou do Edifício Le Grand]</div>
  <div>
    <span class="eyebrow">Sobre mim</span>
    <h2>Bruna <em>Almeida</em></h2>
    <div class="stats"><div><strong>9+</strong><span>anos de clínica</span></div><div><strong>5,0</strong><span>31 avaliações</span></div><div><strong>ACT</strong><span>especialização</span></div></div>
    <p>Sou formada em Psicologia pela Universidade Federal do Rio Grande (FURG) {ph("ano: 2014 ou 2015?")}, mestre em Sociologia pela UFPel e especialista em Terapia de Aceitação e Compromisso (ACT). Também tenho formação em Psicoterapia Analítica Funcional (FAP) pelo Instituto CECONTE e especialização em trabalho social com famílias e comunidades.</p>
    <p>São {ph("9 ou 10")} anos de experiência clínica. Atuei como psicóloga na Prefeitura de Rio Grande e hoje sou professora do curso de Psicologia da Faculdade Anhanguera, onde também supervisiono estágios clínicos.</p>
    <p>{ph("Um parágrafo pessoal da Bruna: por que escolheu a psicologia, como gosta de conduzir as sessões")}</p>
    <ul class="badges"><li>CRP 07/24504</li><li>Analista do comportamento</li><li>ACT · FAP · Mindfulness</li></ul>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <span class="eyebrow">Como começar</span>
  <h2>Do primeiro contato à <em>primeira sessão</em></h2>
  <div class="steps" style="margin-top:24px">
    <div><h3>Mande uma mensagem</h3><p>Pelo WhatsApp, conte brevemente o que procura e se prefere presencial, online ou IPE Saúde.</p></div>
    <div><h3>Escolha o horário</h3><p>Combinamos o melhor dia e horário para você. {ph("prazo médio para primeira consulta")}</p></div>
    <div><h3>Primeira consulta</h3><p>Uma conversa de cerca de 50 minutos para entender sua história e definir objetivos.</p></div>
  </div>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="rating-big">
    <span class="num">5,0</span>
    <div><div class="stars" aria-label="5 de 5 estrelas">★★★★★</div><div>31 avaliações de pacientes no Doctoralia</div></div>
    <a class="btn btn-ghost btn-sm" href="{DOCTORALIA}" target="_blank" rel="noopener">Ler as avaliações</a>
  </div>
  <p style="color:var(--muted);max-width:44em">Os pontos mais citados pelos pacientes são atenção durante a consulta, pontualidade e eficácia do tratamento.</p>
  <p class="ph-block" style="text-align:left">[Depoimentos: o Código de Ética do psicólogo restringe o uso de depoimentos de pacientes em publicidade. Por isso o rascunho só mostra a nota e o link para o Doctoralia. Confirmar com a Bruna antes de exibir trechos.]</p>
</div></section>

<section class="block"><div class="wrap grid-2">
  <div>
    <span class="eyebrow">Onde atendo</span>
    <h2>Consultório no Centro de Rio Grande</h2>
    <p>{ADDR}.</p>
    <p>Atendo também pacientes do Cassino e de São José do Norte, e online para todo o Rio Grande do Sul e o Brasil.</p>
    <p>Horários: {ph("dias e horários")}<br>Estacionamento e acessibilidade: {ph("tem elevador? estacionamento próximo?")}</p>
    <p><a href="/atendimento-online">Como funciona o atendimento online →</a></p>
  </div>
  <div class="map"><iframe title="Mapa do consultório" loading="lazy" src="https://www.google.com/maps?q={MAPS_Q}&output=embed"></iframe></div>
</div></section>

<section class="block alt"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Dúvidas frequentes</span>
  <h2>Perguntas sobre a terapia</h2>
  {faq_html(HOME_FAQ)}
</div></section>
<div style="height:72px"></div>
{cta_band()}
'''

ACT_FAQ = [
    ("O que é Terapia de Aceitação e Compromisso (ACT)?", "A ACT é uma terapia comportamental contextual, apoiada em pesquisa científica, que ajuda a pessoa a se relacionar de forma mais flexível com pensamentos e emoções difíceis e a agir de acordo com os próprios valores."),
    ("A ACT serve para ansiedade?", "Sim. A ACT tem estudos para ansiedade, depressão, estresse, dor crônica e outras dificuldades. Ela é uma das abordagens que uso como base no consultório em Rio Grande e no atendimento online."),
    ("ACT é diferente da TCC?", "As duas são terapias comportamentais. A TCC tradicional costuma focar em mudar o conteúdo dos pensamentos. A ACT foca em mudar a relação com eles, para que deixem de comandar suas escolhas."),
    ("Quanto tempo dura a terapia ACT?", "Depende dos seus objetivos. Na primeira consulta conversamos sobre o que você busca e combinamos como acompanhar a evolução."),
]

act = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › Terapia ACT</div>
  <span class="eyebrow">Terapia ACT em Rio Grande/RS</span>
  <h1>Terapia de Aceitação e Compromisso (ACT) em Rio Grande</h1>
  <p class="lead">Uma terapia comportamental, baseada em evidências, para você parar de lutar contra o que sente e voltar a investir no que importa.</p>
  <div style="margin-top:22px">{wa_btn("Agendar uma consulta")}</div>
</div></section>
<section class="block" style="padding-top:20px"><div class="wrap prose">
  <h2>O que é a ACT</h2>
  <p>A Terapia de Aceitação e Compromisso, conhecida pela sigla em inglês ACT (lê-se “act”), faz parte das chamadas terapias comportamentais contextuais. Ela parte de uma ideia simples: boa parte do sofrimento cresce quando tentamos controlar ou evitar pensamentos e emoções desconfortáveis a qualquer custo.</p>
  <p>Na ACT, o objetivo não é eliminar a ansiedade ou a tristeza, e sim fazer com que elas deixem de decidir por você. Assim sobra espaço para uma vida com mais sentido.</p>
  <h2>Os seis processos da ACT</h2>
  <ul class="checks">
    <li><b>Aceitação:</b> abrir espaço para emoções difíceis em vez de brigar com elas.</li>
    <li><b>Desfusão:</b> ver pensamentos como pensamentos, não como ordens ou verdades.</li>
    <li><b>Momento presente:</b> prestar atenção ao aqui e agora, com apoio de mindfulness.</li>
    <li><b>Eu como contexto:</b> perceber que você é maior do que aquilo que sente.</li>
    <li><b>Valores:</b> esclarecer o que realmente importa para você.</li>
    <li><b>Ação comprometida:</b> dar passos concretos nessa direção, mesmo com desconforto.</li>
  </ul>
  <div class="callout">Sou especialista em ACT e tenho formação em Psicoterapia Analítica Funcional (FAP), outra terapia comportamental contextual que olha para a relação terapêutica como espaço de mudança. Uso mindfulness como parte do trabalho.</div>
  <h2>Para quem a ACT é indicada</h2>
  <p>A ACT é usada com adultos que enfrentam ansiedade, crises de pânico, depressão, estresse, fobia social, TOC e outras dificuldades. Também ajuda quem sente que está “travado” e quer tomar decisões mais alinhadas com o que valoriza.</p>
  <h2>Como é a terapia ACT no consultório</h2>
  <p>As sessões duram cerca de 50 minutos. Começamos entendendo sua história e o que mantém o sofrimento hoje, com base na análise do comportamento. A partir daí, trabalhamos exercícios práticos e combinamos pequenos passos para a semana.</p>
  <p>Atendo presencialmente no Centro de Rio Grande e online para quem está no Cassino, em São José do Norte, em outras cidades do RS ou do Brasil.</p>
  <p>{ph("Opcional: como a Bruna descreve, com as palavras dela, uma sessão típica de ACT")}</p>
  <h2>Perguntas frequentes sobre ACT</h2>
  {faq_html(ACT_FAQ)}
</div></section>
{cta_band("Quer experimentar a ACT?", "Atendimento presencial em Rio Grande e online. Aceito IPE Saúde.")}
'''

DEM_FAQ = [
    ("Preciso estar em crise para começar terapia?", "Não. Muitas pessoas procuram terapia para entender melhor o que sentem, prevenir que algo piore ou passar por uma fase de mudança com mais apoio."),
    ("Você atende adolescentes ou crianças?", "Meu atendimento é voltado a adultos. " + "[CONFIRMAR: atende idosos? a partir de qual idade?]"),
    ("A terapia substitui o acompanhamento psiquiátrico?", "Não. Quando há indicação de medicação, a terapia caminha junto com o acompanhamento médico, e posso conversar com o seu psiquiatra se você quiser."),
]

def dem_section(id_, title, text, items):
    li = "".join(f"<li>{i}</li>" for i in items)
    return f'''<div class="card" id="{id_}" style="margin-bottom:20px">
  <h2 style="font-size:1.6rem">{title}</h2>
  <p style="color:var(--ink)">{text}</p>
  <ul class="tags">{li}</ul>
</div>'''

dem = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › O que eu atendo</div>
  <span class="eyebrow">Psicóloga para adultos em Rio Grande</span>
  <h1>Terapia para ansiedade, depressão e outras demandas em Rio Grande</h1>
  <p class="lead">Atendo adultos no Centro de Rio Grande e online. Veja os temas mais comuns na clínica e como a terapia comportamental e a ACT podem ajudar.</p>
  <div style="margin-top:22px">{wa_btn()}</div>
</div></section>
<section class="block" style="padding-top:20px"><div class="wrap" style="max-width:880px">
{dem_section("ansiedade", "Ansiedade, pânico e fobias", "Quando a preocupação toma conta, o corpo reage: coração acelerado, falta de ar, tensão, dificuldade para dormir. Na terapia você entende o que alimenta a ansiedade e aprende a agir mesmo quando ela aparece, sem deixar que ela decida por você.", ["Transtorno de ansiedade", "Ataques de pânico", "Agorafobia", "Fobias", "Técnicas de respiração", "Controle do medo"])}
{dem_section("depressao", "Depressão e alterações de humor", "Desânimo, perda de interesse, cansaço e a sensação de que nada vai mudar. A terapia ajuda a retomar aos poucos atividades com sentido e a lidar com pensamentos que puxam para baixo.", ["Depressão", "Distimia", "Alterações do humor"])}
{dem_section("relacoes", "Relacionamentos e habilidades sociais", "Dificuldade para se colocar, medo de julgamento, conflitos que se repetem. Trabalhamos habilidades sociais na prática, para você se relacionar com mais segurança.", ["Fobia social", "Treinamento de habilidades sociais", "Conflitos de relacionamento", "Dificuldades no relacionamento"])}
{dem_section("estresse", "Estresse e sobrecarga", "Rotina pesada, cobrança, trabalho e responsabilidades que se acumulam. A terapia ajuda a reconhecer limites e a escolher onde colocar sua energia.", ["Estresse", "Transtornos de estresse", "Mindfulness"])}
{dem_section("toc", "TOC e pensamentos obsessivos", "Pensamentos intrusivos e rituais que consomem tempo. A abordagem comportamental tem estratégias específicas para reduzir o peso desses pensamentos.", ["TOC", "Personalidade obsessivo-compulsiva"])}
{dem_section("trauma", "Trauma, autolesão e personalidade", "Um espaço seguro e sem julgamento para quem passou por eventos difíceis ou usa a autolesão para aliviar o sofrimento.", ["TEPT", "Automutilação", "Transtornos da personalidade"])}
<p class="callout">Se você está em risco ou pensando em se machucar agora, ligue para o CVV no 188 (24 horas, gratuito) ou procure o SAMU (192). A terapia é um acompanhamento contínuo e não substitui o atendimento de urgência.</p>
<h2 style="margin-top:40px">Dúvidas comuns</h2>
{faq_html(DEM_FAQ)}
</div></section>
{cta_band()}
'''

ON_FAQ = [
    ("Qual plataforma é usada no atendimento online?", "[CONFIRMAR plataforma: Google Meet, WhatsApp vídeo, Zoom?]"),
    ("Posso fazer terapia online morando fora de Rio Grande?", "Sim. O atendimento online é para adultos de qualquer cidade do Rio Grande do Sul ou do Brasil."),
    ("Posso alternar entre online e presencial?", "[CONFIRMAR com a Bruna]"),
    ("O IPE Saúde cobre o atendimento online?", "[CONFIRMAR se o IPE Saúde cobre teleconsulta com a Bruna]"),
]

online = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › Online e presencial</div>
  <span class="eyebrow">Atendimento presencial e online</span>
  <h1>Psicóloga online e presencial em Rio Grande/RS</h1>
  <p class="lead">Escolha o formato que cabe na sua rotina: no consultório, no Centro de Rio Grande, ou por vídeo, de onde você estiver.</p>
  <div style="margin-top:22px">{wa_btn()}</div>
</div></section>
<section class="block" style="padding-top:20px"><div class="wrap">
  <div class="grid-2">
    <div class="card">
      <span class="eyebrow">Presencial</span>
      <h2 style="font-size:1.6rem">No consultório</h2>
      <p style="color:var(--ink)">{ADDR}.</p>
      <ul class="checks">
        <li>Ambiente reservado e acolhedor</li>
        <li>Perto de quem trabalha ou mora no Centro</li>
        <li>Opção para quem vem do Cassino ou de São José do Norte</li>
        <li>Horários: {ph("dias e horários")}</li>
      </ul>
    </div>
    <div class="card">
      <span class="eyebrow">Online</span>
      <h2 style="font-size:1.6rem">Por vídeo</h2>
      <p style="color:var(--ink)">Mesma estrutura e cuidado das sessões presenciais, com cerca de 50 minutos.</p>
      <ul class="checks">
        <li>Para adultos em todo o RS e no Brasil</li>
        <li>Sem deslocamento, ideal para rotinas corridas</li>
        <li>Basta um lugar reservado e boa conexão</li>
        <li>Plataforma: {ph("Meet, Zoom, WhatsApp?")}</li>
      </ul>
    </div>
  </div>
  <div class="map" style="margin-top:32px"><iframe title="Mapa do consultório" loading="lazy" src="https://www.google.com/maps?q={MAPS_Q}&output=embed"></iframe></div>
  <div style="max-width:820px;margin:48px auto 0">
    <h2>Dicas para a sessão online</h2>
    <ul class="checks">
      <li>Escolha um lugar onde ninguém possa ouvir a conversa.</li>
      <li>Use fone de ouvido, se possível.</li>
      <li>Deixe o celular carregado ou ligado na tomada.</li>
      <li>Entre alguns minutos antes para testar câmera e microfone.</li>
    </ul>
    <h2 style="margin-top:40px">Perguntas frequentes</h2>
    {faq_html(ON_FAQ)}
  </div>
</div></section>
{cta_band()}
'''

IPE_FAQ = [
    ("Você atende pelo IPE Saúde?", "Sim, atendo pelo IPE Saúde em Rio Grande. O Doctoralia também lista o IPERS Saúde."),
    ("O que preciso levar para a consulta pelo IPE?", "[CONFIRMAR documentos: carteirinha, guia, pedido médico?]"),
    ("Preciso de encaminhamento médico?", "[CONFIRMAR com a Bruna como funciona a autorização]"),
    ("Quantas sessões o IPE cobre?", "[CONFIRMAR limite de sessões e se há coparticipação]"),
]

ipe = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › IPE Saúde</div>
  <span class="eyebrow">Convênio</span>
  <h1>Psicóloga que atende IPE Saúde em Rio Grande</h1>
  <p class="lead">Servidor ou dependente do IPE Saúde? Você pode fazer terapia comigo pelo seu plano, no consultório no Centro de Rio Grande.</p>
  <div style="margin-top:22px">{wa_btn("Agendar pelo IPE Saúde")}</div>
</div></section>
<section class="block" style="padding-top:20px"><div class="wrap prose">
  <h2>Como funciona o atendimento pelo IPE Saúde</h2>
  <p>{ph("Passo a passo do IPE com as palavras da Bruna: como agendar, autorização, documentos, coparticipação, limite de sessões")}</p>
  <div class="steps" style="margin:24px 0">
    <div><h3>Fale comigo</h3><p>Pelo WhatsApp, diga que vai usar o IPE Saúde.</p></div>
    <div><h3>{ph("Autorização")}</h3><p>{ph("o que o paciente precisa fazer")}</p></div>
    <div><h3>Primeira consulta</h3><p>No consultório, com cerca de 50 minutos.</p></div>
  </div>
  <h2>Terapia comportamental e ACT pelo plano</h2>
  <p>Pelo IPE Saúde você tem acesso à mesma terapia que ofereço no particular: terapia comportamental com base na ACT, para ansiedade, depressão, estresse e outras demandas de adultos.</p>
  <p>Sem plano? O atendimento particular também está disponível, com pagamento em dinheiro, PIX ou transferência.</p>
  <h2>Perguntas frequentes sobre IPE Saúde</h2>
  {faq_html(IPE_FAQ)}
</div></section>
{cta_band("Vai usar o IPE Saúde?", "Mande uma mensagem e eu explico como agendar.")}
'''

PAGES = [
    ("/", "index.html",
     "Psicóloga em Rio Grande/RS | Bruna Almeida · Terapia ACT",
     "Psicóloga em Rio Grande/RS especializada em Terapia de Aceitação e Compromisso (ACT). Adultos, presencial no Centro e online. Aceita IPE Saúde. CRP 07/24504.",
     home, [schema_business(), schema_person(), schema_faq(HOME_FAQ)], None),
    ("/terapia-act-rio-grande", "terapia-act-rio-grande.html",
     "Terapia ACT em Rio Grande/RS | Psicóloga Bruna Almeida",
     "Terapia de Aceitação e Compromisso (ACT) em Rio Grande com a psicóloga Bruna Almeida, especialista em ACT. Presencial no Centro e online.",
     act, [schema_business(), schema_faq(ACT_FAQ)], "Terapia ACT"),
    ("/ansiedade-depressao-rio-grande", "ansiedade-depressao-rio-grande.html",
     "Psicóloga para ansiedade e depressão em Rio Grande | Bruna Almeida",
     "Terapia para ansiedade, pânico, depressão, estresse, fobia social e TOC em Rio Grande/RS. Psicóloga para adultos, presencial e online.",
     dem, [schema_business(), schema_faq([(q, a) for q, a in DEM_FAQ if "[" not in a])], "O que eu atendo"),
    ("/atendimento-online", "atendimento-online.html",
     "Psicóloga online e presencial em Rio Grande/RS | Bruna Almeida",
     "Terapia online para todo o RS e o Brasil, ou presencial no Centro de Rio Grande. Psicóloga Bruna Almeida, CRP 07/24504.",
     online, [schema_business()], "Online e presencial"),
    ("/ipe-saude", "ipe-saude.html",
     "Psicóloga IPE Saúde em Rio Grande/RS | Bruna Almeida",
     "Psicóloga que atende IPE Saúde em Rio Grande/RS. Terapia comportamental e ACT para adultos no Centro da cidade.",
     ipe, [schema_business()], "IPE Saúde"),
]

FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#5f7a63"/><text x="32" y="43" font-family="Georgia,serif" font-size="32" text-anchor="middle" fill="#faf7f2">B</text></svg>'

def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(ROOT, "src", "style.css"), os.path.join(OUT, "style.css"))
    with open(os.path.join(OUT, "favicon.svg"), "w") as f:
        f.write(FAVICON)
    for path, fname, title, desc, body, schemas, crumb in PAGES:
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
            f.write(page(path, title, desc, body, schemas, crumb))
    urls = "".join(f"<url><loc>{DOMAIN}{p[0]}</loc></url>" for p in PAGES)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write("User-agent: *\nDisallow: /\n" if NOINDEX else f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    with open(os.path.join(OUT, "vercel.json"), "w") as f:
        json.dump({"cleanUrls": True, "trailingSlash": False}, f)
    print("ok", len(PAGES), "páginas")

if __name__ == "__main__":
    main()
