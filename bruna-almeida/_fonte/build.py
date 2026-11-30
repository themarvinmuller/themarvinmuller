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
    ("/toc-rio-grande", "TOC"),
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

def cta_band(title="Agende uma consulta", text="Me chame no WhatsApp. Atendo no Centro de Rio Grande e online."):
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
<meta name="theme-color" content="#faf7f2">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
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
    ("Como é a primeira consulta?", "Na primeira consulta eu quero entender o que trouxe você até aqui: o que está acontecendo, desde quando e como isso aparece no seu dia a dia. A consulta dura cerca de 50 minutos."),
    ("Você atende pelo IPE Saúde?", "Sim. Atendo pelo IPE Saúde e pelo IPERS Saúde. Me chame no WhatsApp que eu explico como fazer o agendamento pelo plano."),
    ("Atende online?", "Sim. A consulta online é por vídeo e segue o mesmo formato da presencial. Atendo adultos de qualquer cidade."),
    ("Qual é a sua abordagem?", "Trabalho com terapia comportamental (análise do comportamento). Tenho especialização em Terapia de Aceitação e Compromisso (ACT), formação em Psicoterapia Analítica Funcional (FAP) e uso mindfulness nos atendimentos."),
    ("Preciso de psiquiatra também?", "Depende do caso. Em alguns quadros, como TOC e depressão, o tratamento costuma funcionar melhor com terapia e acompanhamento psiquiátrico juntos. Se for indicado, eu converso com você sobre isso."),
    ("Qual o valor da consulta?", "O valor é passado pelo WhatsApp. Aceito Pix, dinheiro, transferência, IPE Saúde e IPERS Saúde."),
]

home = f'''
<section class="hero"><div class="wrap">
  <div>
    <p class="kicker">Psicóloga · CRP 07/24504 · Rio Grande/RS</p>
    <h1>Bruna Almeida, psicóloga em Rio Grande</h1>
    <p class="lead">Atendo adultos no Centro de Rio Grande e online. Trabalho com terapia comportamental e Terapia de Aceitação e Compromisso (ACT), principalmente com ansiedade, depressão e TOC.</p>
    <div class="ctas">{wa_btn()}<a class="btn btn-ghost" href="#sobre">Conhecer meu trabalho</a></div>
    <ul class="badges">
      <li>Nota 5,0 em 31 avaliações no Doctoralia</li>
      <li>Atende IPE Saúde</li>
      <li>Presencial e online</li>
    </ul>
  </div>
  <div class="portrait"><div class="ph-block">[Foto da Bruna (pode ser uma do Instagram)]</div></div>
</div></section>

<section class="block alt" id="sobre"><div class="wrap grid-2">
  <div>
    <h2>Como eu trabalho</h2>
    <p>Na terapia comportamental, a gente parte de uma ideia: todo comportamento tem uma função, por mais difícil que seja perceber. Por isso as primeiras sessões são para entender o que está acontecendo com você, em que situações o sofrimento aparece e o que faz ele se manter.</p>
    <p>Com isso em mãos, trabalhamos juntos formas mais saudáveis de lidar com o que você sente. O objetivo é que, com o tempo, você consiga observar e cuidar de si mesmo sem depender da terapia.</p>
    <p>Cada pessoa é única e cada caso pede um plano próprio. Não existe receita pronta.</p>
  </div>
  <div>
    <h2>Formação</h2>
    <ul class="list">
      <li>Psicologia pela Universidade Federal do Rio Grande (FURG) {ph("2014 ou 2015?")}</li>
      <li>Mestrado em Sociologia pela UFPel</li>
      <li>Especialização em Terapia de Aceitação e Compromisso (ACT)</li>
      <li>Formação em Psicoterapia Analítica Funcional (FAP) pelo Instituto CECONTE</li>
      <li>Especialização em trabalho social com famílias e comunidades</li>
    </ul>
    <h2 style="margin-top:32px">Experiência</h2>
    <ul class="list">
      <li>{ph("9 ou 10")} anos de clínica</li>
      <li>Psicóloga na Prefeitura de Rio Grande</li>
      <li>Professora do curso de Psicologia da Faculdade Anhanguera, em Rio Grande, onde também supervisiono estágios clínicos</li>
    </ul>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <h2>O que eu atendo</h2>
  <p class="intro">Atendo adultos. Estes são os temas que mais aparecem no consultório:</p>
  <div class="grid-3">
    <a class="card link" href="/toc-rio-grande"><h3>TOC</h3><p>Pensamentos que se repetem, rituais de contagem, verificação ou limpeza, arrancar cabelo, coçar a pele até ferir.</p></a>
    <a class="card link" href="/ansiedade-depressao-rio-grande#ansiedade"><h3>Ansiedade e pânico</h3><p>Preocupação o tempo todo, crises de pânico, medo de sentir medo, fobias e agorafobia.</p></a>
    <a class="card link" href="/ansiedade-depressao-rio-grande#depressao"><h3>Depressão</h3><p>Desânimo, falta de interesse pelas coisas, distimia e alterações de humor.</p></a>
    <a class="card link" href="/ansiedade-depressao-rio-grande#relacoes"><h3>Fobia social e relacionamentos</h3><p>Medo de julgamento, dificuldade de se colocar, conflitos que se repetem.</p></a>
    <a class="card link" href="/ansiedade-depressao-rio-grande#estresse"><h3>Estresse</h3><p>Sobrecarga, cobrança e cansaço que não passa com descanso.</p></a>
    <a class="card link" href="/ansiedade-depressao-rio-grande#trauma"><h3>Trauma e autolesão</h3><p>Acompanhamento para TEPT e para quem se machuca como forma de aliviar a dor.</p></a>
  </div>
</div></section>

<section class="block alt"><div class="wrap grid-2">
  <div>
    <h2>Terapia de Aceitação e Compromisso (ACT)</h2>
    <p>Na ACT, a gente entende que o problema não são os pensamentos ou as emoções em si. O sofrimento cresce quando passamos a tratar o que pensamos como verdade absoluta e quando gastamos energia tentando controlar ou fugir de tudo que incomoda.</p>
    <p>Na terapia você aprende a perceber esses pensamentos de outro jeito e a fazer escolhas a partir do que é importante para você.</p>
    <a class="btn btn-ghost" href="/terapia-act-rio-grande">Entender melhor a ACT</a>
  </div>
  <div>
    <h2>Mindfulness</h2>
    <p>Uso mindfulness como parte do tratamento, principalmente na ansiedade. É uma técnica estudada e validada, que ajuda no autoconhecimento, na autoaceitação e na atenção, além de ajudar a relaxar.</p>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <h2>Como agendar</h2>
  <ol class="steps">
    <li><h3>Me chame no WhatsApp</h3><p>Diga se prefere presencial ou online e se vai usar o IPE Saúde.</p></li>
    <li><h3>Combinamos o horário</h3><p>Vemos juntos o melhor dia e horário. {ph("horários de atendimento")}</p></li>
    <li><h3>Primeira consulta</h3><p>Cerca de 50 minutos, no consultório ou por vídeo.</p></li>
  </ol>
</div></section>

<section class="block alt"><div class="wrap grid-2">
  <div>
    <h2>Consultório</h2>
    <p>{ADDR}</p>
    <p>Recebo também pacientes do Cassino e de São José do Norte. O atendimento online é para adultos de qualquer cidade.</p>
    <p>Horários: {ph("dias e horários")}</p>
    <p><a href="{DOCTORALIA}" target="_blank" rel="noopener">Ver avaliações no Doctoralia</a> (nota 5,0, 31 avaliações)</p>
  </div>
  <div class="map"><iframe title="Mapa do consultório" loading="lazy" src="https://www.google.com/maps?q={MAPS_Q}&output=embed"></iframe></div>
</div></section>

<section class="block"><div class="wrap" style="max-width:820px">
  <h2>Perguntas frequentes</h2>
  {faq_html(HOME_FAQ)}
</div></section>
{cta_band()}
'''

ACT_FAQ = [
    ("O que é a Terapia de Aceitação e Compromisso?", "É uma terapia que faz parte das Terapias Comportamentais Contextuais. Ela ajuda a pessoa a se relacionar de outro jeito com pensamentos e emoções difíceis e a agir de acordo com o que é importante para ela."),
    ("A ACT ajuda com ansiedade?", "Sim. Muita gente sofre com o medo de sentir ansiedade, e isso costuma acontecer quando lidamos com as nossas emoções de forma punitiva. A ACT tem muito a ajudar nesse processo."),
    ("ACT serve para TOC?", "Sim. No TOC, o sofrimento aumenta quando a pessoa se prende aos pensamentos obsessivos e tenta eliminá-los a todo custo. A ACT trabalha justamente essa relação com os pensamentos."),
    ("Quanto tempo dura a terapia?", "Não tem resposta única. Depende do que você está vivendo e dos seus objetivos. Na primeira consulta a gente conversa sobre isso."),
]

act = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › Terapia ACT</div>
  <h1>Terapia de Aceitação e Compromisso (ACT) em Rio Grande</h1>
  <p class="lead">Sou especialista em ACT e uso essa abordagem como base dos meus atendimentos, presenciais no Centro de Rio Grande e online.</p>
  <div style="margin-top:22px">{wa_btn("Agendar uma consulta")}</div>
</div></section>
<section class="block" style="padding-top:20px"><div class="wrap prose">
  <h2>O que é a ACT</h2>
  <p>A ACT (Terapia de Aceitação e Compromisso) faz parte das Terapias Comportamentais Contextuais. Ela parte da ideia de que o problema não são os pensamentos ou as emoções em si.</p>
  <p>O sofrimento aumenta por dois caminhos principais:</p>
  <ul class="list">
    <li><b>Fusão com os pensamentos:</b> quando a gente trata o que pensa como uma verdade absoluta e deixa isso decidir o que faz.</li>
    <li><b>Esquiva experiencial:</b> quando a gente tenta o tempo todo controlar, evitar ou eliminar qualquer desconforto.</li>
  </ul>
  <p>Na terapia você aprende a perceber os pensamentos como pensamentos, a abrir espaço para emoções difíceis e a fazer escolhas a partir dos seus valores.</p>
  <h2>Como é na prática</h2>
  <p>As consultas duram cerca de 50 minutos. Junto com a ACT uso a análise funcional, da análise do comportamento: buscamos entender a função de cada comportamento, em que situações ele aparece e o que mantém o sofrimento. Não existe uma resposta pronta para cada caso, e essa é uma das riquezas das terapias comportamentais.</p>
  <p>Também tenho formação em Psicoterapia Analítica Funcional (FAP), que olha para a própria relação entre paciente e terapeuta como espaço de mudança, e uso mindfulness.</p>
  <h2>Para quem é indicada</h2>
  <p>Atendo com ACT adultos com ansiedade, pânico, depressão, TOC, fobia social, estresse e outras dificuldades.</p>
  <h2>Perguntas frequentes</h2>
  {faq_html(ACT_FAQ)}
</div></section>
{cta_band("Quer saber se a ACT faz sentido para você?", "Me chame no WhatsApp. Atendo no Centro de Rio Grande e online.")}
'''

TOC_FAQ = [
    ("TOC tem tratamento?", "Sim. O TOC é tratável com terapia comportamental e, quando indicado, com acompanhamento psiquiátrico. Não tratar pode fazer os sintomas piorarem com o tempo."),
    ("Pensamentos intrusivos de conteúdo sexual ou agressivo são TOC?", "Esse tema é comum no TOC. Para saber se é o seu caso, é preciso uma avaliação individual, olhando também o quanto isso atrapalha a sua rotina."),
    ("Contar coisas o tempo todo pode ser TOC?", "Pode. A contagem é um ritual comum. Cada pessoa expressa os sintomas de um jeito, por isso a avaliação é individual."),
    ("Arrancar cabelo ou coçar a pele até ferir tem a ver com TOC?", "Arrancar o cabelo pode ser tricotilomania, que é do mesmo grupo do TOC. Coçar a pele até ferir também costuma vir junto com pensamentos obsessivos. Os dois são tratáveis com terapia comportamental."),
    ("Preciso tomar remédio?", "Nem sempre. Em muitos casos de TOC o melhor resultado vem de terapia e acompanhamento psiquiátrico juntos. Se for o seu caso, conversamos sobre isso."),
]

toc = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › TOC</div>
  <h1>Tratamento para TOC em Rio Grande</h1>
  <p class="lead">O TOC é um dos temas com que mais trabalho. É um quadro tratável com terapia comportamental, no consultório no Centro de Rio Grande ou online.</p>
  <div style="margin-top:22px">{wa_btn("Agendar uma consulta")}</div>
</div></section>
<section class="block" style="padding-top:20px"><div class="wrap prose">
  <h2>O que é o TOC</h2>
  <p>O Transtorno Obsessivo-Compulsivo envolve pensamentos obsessivos, que aparecem sem a pessoa querer e causam muito desconforto, e rituais ou compulsões que a pessoa faz para tentar aliviar esse desconforto.</p>
  <p>Cada paciente expressa os sintomas de um jeito. Alguns exemplos que aparecem no consultório:</p>
  <ul class="list">
    <li>Pensamentos intrusivos, inclusive de conteúdo sexual ou agressivo</li>
    <li>Contagem, verificação, limpeza ou organização repetidas</li>
    <li>Acumular objetos ou recolher coisas na rua</li>
    <li>Arrancar o cabelo (tricotilomania) ou coçar a pele até ferir</li>
    <li>Dificuldade para começar tarefas, demora para terminar trabalhos e queda no rendimento nos estudos</li>
  </ul>
  <h2>Como é o tratamento</h2>
  <p>Trabalho com terapia comportamental e Terapia de Aceitação e Compromisso (ACT). No TOC, o sofrimento aumenta quando a pessoa se prende aos pensamentos como se fossem verdade e tenta eliminá-los a qualquer custo. Na terapia trabalhamos essa relação com os pensamentos e a redução dos rituais.</p>
  <p>Quando é indicado, o tratamento acontece junto com acompanhamento psiquiátrico.</p>
  <h2>Perguntas frequentes sobre TOC</h2>
  {faq_html(TOC_FAQ)}
</div></section>
{cta_band("Quer conversar sobre o que você está vivendo?", "Me chame no WhatsApp. Atendo no Centro de Rio Grande e online, e aceito IPE Saúde.")}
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
  <h1>Terapia para ansiedade, depressão e outras demandas em Rio Grande</h1>
  <p class="lead">Atendo adultos no Centro de Rio Grande e online. Veja os temas mais comuns na clínica e como a terapia comportamental e a ACT podem ajudar.</p>
  <div style="margin-top:22px">{wa_btn()}</div>
</div></section>
<section class="block" style="padding-top:20px"><div class="wrap" style="max-width:880px">
{dem_section("ansiedade", "Ansiedade, pânico e fobias", "Quando a preocupação toma conta, o corpo reage: coração acelerado, falta de ar, tensão, dificuldade para dormir. Na terapia você entende o que alimenta a ansiedade e aprende a agir mesmo quando ela aparece, sem deixar que ela decida por você.", ["Transtorno de ansiedade", "Ataques de pânico", "Agorafobia", "Fobias", "Técnicas de respiração", "Controle do medo"])}
{dem_section("depressao", "Depressão e alterações de humor", "Desânimo, perda de interesse, cansaço e a sensação de que nada vai mudar. A terapia ajuda a retomar aos poucos atividades com sentido e a lidar com pensamentos que puxam para baixo.", ["Depressão", "Distimia", "Alterações do humor"])}
{dem_section("relacoes", "Relacionamentos e habilidades sociais", "Dificuldade para se colocar, medo de julgamento, conflitos que se repetem. Trabalhamos habilidades sociais na prática, para você se relacionar com mais segurança.", ["Fobia social", "Treinamento de habilidades sociais", "Conflitos de relacionamento", "Dificuldades no relacionamento"])}
{dem_section("estresse", "Estresse e sobrecarga", "Rotina pesada, cobrança, trabalho e responsabilidades que se acumulam. A terapia ajuda a reconhecer limites e a escolher onde colocar sua energia.", ["Estresse", "Transtornos de estresse", "Mindfulness"])}
{dem_section("toc", "TOC e pensamentos obsessivos", "Pensamentos intrusivos e rituais que consomem tempo. É um quadro tratável com terapia comportamental. <a href=\"/toc-rio-grande\">Leia mais sobre TOC</a>.", ["TOC", "Personalidade obsessivo-compulsiva"])}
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
  <h1>Psicóloga online e presencial em Rio Grande/RS</h1>
  <p class="lead">Escolha o formato que cabe na sua rotina: no consultório, no Centro de Rio Grande, ou por vídeo, de onde você estiver.</p>
  <div style="margin-top:22px">{wa_btn()}</div>
</div></section>
<section class="block" style="padding-top:20px"><div class="wrap">
  <div class="grid-2">
    <div class="card">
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
    ("/toc-rio-grande", "toc-rio-grande.html",
     "Tratamento para TOC em Rio Grande/RS | Psicóloga Bruna Almeida",
     "Psicóloga em Rio Grande que trata TOC com terapia comportamental e ACT. Pensamentos intrusivos, rituais, tricotilomania. Presencial e online, aceita IPE Saúde.",
     toc, [schema_business(), schema_faq(TOC_FAQ)], "TOC"),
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
