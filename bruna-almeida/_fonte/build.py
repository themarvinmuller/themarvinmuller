#!/usr/bin/env python3
"""Gera o rascunho do site da Bruna Almeida em ./dist (HTML estático).
Edite os textos aqui e rode: python3 build.py
"""
import json, os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "dist")

# Domínio definitivo (ainda não registrado). Quando o domínio estiver apontado para a Vercel,
# mude DOMINIO_ATIVO para True: canonical, sitemap e imagem de compartilhamento passam a usar o domínio
# e o site sai do noindex.
DOMINIO_ATIVO = False
DOMAIN = "https://psibrunaalmeida.com.br"
PREVIEW = "https://bruna-almeida-psicologa.vercel.app"
PUBLIC = DOMAIN if DOMINIO_ATIVO else PREVIEW  # base da imagem de compartilhamento

# Google Ads: preencha quando a conta existir (ex.: "AW-123456789" e "AW-123456789/AbCdEf").
# Sem esses valores nenhum script de terceiros é carregado, mas todo clique no WhatsApp
# já vai para o dataLayer como evento "whatsapp_click" (pronto para o Google Tag Manager).
ADS_ID = ""        # ex.: "AW-123456789"
ADS_WA_LABEL = ""  # rótulo da conversão "clique no WhatsApp"

HORARIO = "Segunda a sexta, das 8h às 18h"
HORARIO_NOTA = f"{HORARIO}, presencial ou online, com horário marcado."
FOTO = "bruna.jpg" if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "bruna.jpg")) else None
NOINDEX = not DOMINIO_ATIVO  # enquanto não houver domínio, o preview não entra no Google

WA_NUM = "5553984477345"
WA_TXT = "Ol%C3%A1%2C%20Bruna!%20Vim%20pelo%20site%20e%20gostaria%20de%20agendar%20uma%20consulta."
WA = f"https://wa.me/{WA_NUM}?text={WA_TXT}"
TEL_FMT = "(53) 98447-7345"
ADDR = "Rua Zalony, 160, sala 905, Edifício Le Grand, Centro, Rio Grande/RS, CEP 96200-070"
MAPS_Q = "Rua+Zalony+160+Centro+Rio+Grande+RS"
DOCTORALIA = "https://www.doctoralia.com.br/bruna-almeida/psicologo/rio-grande"
INSTAGRAM = "https://www.instagram.com/psibrunaalmeida/"

def ph(t):
    return f'<em class="ph">[{t}]</em>'

WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16 3C8.8 3 3 8.7 3 15.8c0 2.5.7 4.9 2 7L3 29l6.4-2c2 1.1 4.3 1.7 6.6 1.7 7.2 0 13-5.7 13-12.8C29 8.7 23.2 3 16 3zm0 23.4c-2.1 0-4.1-.6-5.9-1.6l-.4-.3-3.8 1.2 1.2-3.7-.3-.4c-1.2-1.8-1.8-3.8-1.8-5.9C5 9.9 9.9 5.2 16 5.2s11 4.7 11 10.6-4.9 10.6-11 10.6zm6-7.9c-.3-.2-2-1-2.3-1.1-.3-.1-.5-.2-.8.2-.2.3-.9 1.1-1.1 1.3-.2.2-.4.3-.7.1-.3-.2-1.4-.5-2.7-1.7-1-.9-1.7-2-1.9-2.3-.2-.3 0-.5.2-.7l.5-.6c.2-.2.2-.3.3-.6.1-.2 0-.4 0-.6-.1-.2-.8-1.8-1-2.5-.3-.7-.5-.6-.8-.6h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.7s1.2 3.1 1.4 3.4c.2.2 2.4 3.6 5.8 5 .8.3 1.4.5 1.9.7.8.3 1.5.2 2.1.1.6-.1 2-.8 2.2-1.6.3-.8.3-1.4.2-1.6-.1-.1-.3-.2-.6-.3z"/></svg>'

def wa_btn(label="Agendar pelo WhatsApp", extra="", href=None):
    return f'<a class="btn btn-wa {extra}" href="{href or WA}" target="_blank" rel="noopener">{WA_SVG}{label}</a>'

# Mensagem do WhatsApp por assunto, para a Bruna saber de onde veio o contato.
WA_MSG = {
    "toc": "Olá, Bruna! Vi sua página sobre TOC e gostaria de agendar uma consulta.",
    "ansiedade": "Olá, Bruna! Vi sua página sobre ansiedade e depressão e gostaria de agendar uma consulta.",
    "comportamental": "Olá, Bruna! Vi sua página sobre terapia comportamental e gostaria de agendar uma consulta.",
    "act": "Olá, Bruna! Vi sua página sobre ACT e gostaria de agendar uma consulta.",
    "ipe": "Olá, Bruna! Tenho IPE/Unimed e gostaria de saber sobre o desconto.",
    "online": "Olá, Bruna! Vi seu site e gostaria de agendar uma consulta online.",
}
PAGE_ASSUNTO = {
    "/toc-rio-grande": "toc", "/ansiedade-depressao-rio-grande": "ansiedade",
    "/terapia-comportamental-rio-grande": "comportamental", "/terapia-act-rio-grande": "act",
    "/ipe-saude": "ipe", "/atendimento-online": "online",
}

def wa_link(assunto):
    from urllib.parse import quote
    return f"https://wa.me/{WA_NUM}?text=" + quote(WA_MSG[assunto])

# Só existe quando ADS_ID estiver preenchido: sem conta, nenhum script de terceiros é carregado.
def gads_head():
    if not ADS_ID:
        return ""
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={ADS_ID}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}"
            f"gtag('js',new Date());gtag('config','{ADS_ID}');"
            f"document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[href*=\"wa.me\"],a[href^=\"tel:\"]');"
            f"if(!a)return;gtag('event','conversion',{{send_to:'{ADS_ID}/{ADS_WA_LABEL}'}});}});</script>")

NAV = [
    ("/", "Início"),
    ("/terapia-comportamental-rio-grande", "Terapia comportamental"),
    ("/terapia-act-rio-grande", "ACT"),
    ("/toc-rio-grande", "TOC"),
    ("/ansiedade-depressao-rio-grande", "O que eu atendo"),
    ("/atendimento-online", "Online"),
    ("/ipe-saude", "IPE e Unimed"),
]

def schema_business():
    return {
        "@context": "https://schema.org",
        "@type": ["MedicalBusiness", "LocalBusiness"],
        "@id": DOMAIN + "/#consultorio",
        "name": "Bruna Almeida – Psicóloga em Rio Grande",
        "description": "Psicóloga clínica em Rio Grande/RS. Terapia comportamental e Terapia de Aceitação e Compromisso (ACT) para adultos, presencial no Centro e online para todo o Brasil e brasileiros no exterior. Desconto para IPE Saúde e Unimed.",
        "url": DOMAIN + "/",
        "telephone": "+55-53-98447-7345",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Rua Zalony, 160, sala 905, Edifício Le Grand",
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
            {"@type": "Country", "name": "Brasil"},
        ],
        "paymentAccepted": "Dinheiro, PIX, Transferência bancária",
        "knowsLanguage": "pt-BR",
        "sameAs": [DOCTORALIA, INSTAGRAM],
        "founder": {"@id": DOMAIN + "/#bruna"},
        "image": DOMAIN + "/consultorio-poltronas.jpg",
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "opens": "08:00", "closes": "18:00"}],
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
        "knowsAbout": ["Terapia comportamental", "Terapia de Aceitação e Compromisso (ACT)", "Análise do comportamento", "Transtorno Obsessivo-Compulsivo (TOC)", "Psicoterapia Analítica Funcional (FAP)", "Mindfulness", "Ansiedade", "Depressão", "Habilidades sociais"],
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

def cta_band(title="Agende uma consulta", text="Me chame no WhatsApp. Atendo no Centro de Rio Grande e online para todo o Brasil."):
    return f'''
<section class="contato"><div class="wrap">
  <h2>{title}</h2>
  <p>{text}</p>
  <a class="fone" href="{WA}" target="_blank" rel="noopener">{TEL_FMT}</a>
  <p class="fone-nota">WhatsApp e telefone</p>
</div></section>'''


WAVE_D = "M16.00,142.30 C23.68,133.20 32.00,129.00 42.88,135.30 C53.12,141.60 64.00,129.70 80.00,136.00 L200.00,136.00 L200.00,138.52 L80.00,138.52 C64.00,138.70 53.12,150.60 42.88,144.30 C32.00,137.10 23.68,137.70 16.00,142.30 Z"
LOTUS_D = ["M112.00,132.00 C137.00,97.00 125.75,52.00 112.00,32.00 C98.25,52.00 87.00,97.00 112.00,132.00",
    "M109.00,132.00 C116.63,97.55 93.15,68.10 76.00,58.00 C72.05,77.50 78.27,114.65 109.00,132.00",
    "M115.00,132.00 C145.73,114.65 151.95,77.50 148.00,58.00 C130.85,68.10 107.37,97.55 115.00,132.00",
    "M107.00,132.00 C93.27,106.48 62.39,96.10 46.00,96.00 C54.01,110.30 78.03,132.32 107.00,132.00",
    "M117.00,132.00 C145.97,132.32 169.99,110.30 178.00,96.00 C161.61,96.10 130.73,106.48 117.00,132.00"]

def _lotus():
    petals = "".join(f'<path class="p{i}" pathLength="1" d="{d}"/>' for i, d in enumerate(LOTUS_D))
    return (f'<svg class="lotus" viewBox="40 28 145 110" aria-hidden="true">'
            f'<ellipse class="r1" cx="112" cy="137" rx="46" ry="5" fill="none" stroke="#F4F4F1" stroke-width="1.4"/>'
            f'<ellipse class="r2" cx="112" cy="137" rx="46" ry="5" fill="none" stroke="#F4F4F1" stroke-width="1.2"/>'
            f'<g class="flor" fill="none" stroke="#F4F4F1" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">{petals}</g></svg>')

RAIL = f'<div class="agua" aria-hidden="true">{_lotus()}</div>'

CUR = ' aria-current="page"'
REVEAL_JS = "<script>(function(){if(!('IntersectionObserver' in window))return;var els=document.querySelectorAll('section.block .wrap');var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});els.forEach(function(el){el.classList.add('reveal');io.observe(el)})})();</script>"

def page(path, title, desc, body, schemas, crumb=None):
    canonical = DOMAIN + (path if path != "/" else "/")
    nav = "".join(
        f'<a href="{href}"{CUR if href == path else ""}>{label}</a>' for href, label in NAV
    )
    if crumb:
        schemas = schemas + [schema_crumbs(path, crumb)]
    if 'class="page-head"' in body:
        i = body.index('</div></section>', body.index('class="page-head"'))
        body = body[:i] + '</div>' + RAIL + '</section>' + body[i+len('</div></section>'):]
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
<meta property="og:image" content="{PUBLIC}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="BR-RS">
<meta name="geo.placename" content="Rio Grande">
<meta name="theme-color" content="#6B1E2E">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Alegreya:ital,wght@0,500;0,600;1,500&family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
{gads_head()}
{ld}
</head>
<body>
<header class="site"><div class="wrap">
  <a class="brand" href="/" aria-label="Bruna Almeida, psicóloga. Página inicial"><img src="/logo.svg" alt="Bruna Almeida, psicóloga" width="185" height="62"></a>
  <button class="menu-btn" aria-expanded="false" aria-controls="menu" onclick="var n=document.getElementById('menu');var o=n.classList.toggle('open');this.setAttribute('aria-expanded',o)">Menu</button>
  <nav class="main" id="menu">{nav}{wa_btn("Agendar", "btn-sm")}</nav>
</div></header>
<main>
{body}
</main>
<footer class="site"><div class="wrap">
  <div class="cols">
    <div>
      <img class="flogo" src="/logo-escuro.svg" alt="Bruna Almeida, psicóloga" width="210" height="70">
      <p>Psicóloga clínica em Rio Grande/RS. Terapia comportamental e ACT para adultos.<br>CRP 07/24504</p>
      <p>{ADDR}</p>
      <p>{HORARIO}, com horário marcado.</p>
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
        <li><a href="https://www.google.com/maps?q={MAPS_Q}" target="_blank" rel="noopener">Ver no Google Maps</a></li>
        <li><a href="{DOCTORALIA}" target="_blank" rel="noopener">Perfil no Doctoralia</a></li>
      </ul>
    </div>
  </div>
  <div class="legal">
    Este site não oferece atendimento de urgência. Em situação de crise, ligue para o CVV (188, 24 horas, gratuito) ou procure o SAMU (192) ou a emergência mais próxima.
    <br>© 2026 Bruna Almeida, psicóloga, CRP 07/24504
  </div>
</div></footer>
<a class="wa-float" href="{WA}" target="_blank" rel="noopener" aria-label="Conversar no WhatsApp">{WA_SVG}</a>
</body>
</html>'''

# ---------------------------------------------------------------- páginas

DESCONTO = "Atendimento particular com desconto para quem tem IPE Saúde ou Unimed"

HOME_FAQ = [
    ("Como é a primeira consulta?", "Na primeira consulta eu quero entender o que trouxe você até aqui: o que está acontecendo, desde quando e como isso aparece no seu dia a dia. As sessões duram 50 minutos."),
    ("Quem você atende?", "Atendo adultos, homens e mulheres, a maioria entre 20 e 40 e poucos anos. Não atendo crianças nem casos de psicose."),
    ("Você atende pelo IPE Saúde ou pela Unimed?", "O atendimento é particular, mas dou desconto para quem tem IPE Saúde ou Unimed. Emito nota fiscal eletrônica, que você pode usar para pedir reembolso se o seu plano oferecer."),
    ("Você faz TCC?", "Muita gente procura por TCC, a terapia cognitivo-comportamental. Eu trabalho com terapia comportamental (análise do comportamento) e com a ACT, que faz parte da chamada terceira geração das terapias comportamentais. São abordagens da mesma família, com base em pesquisa, e na primeira consulta eu explico como funciona na prática."),
    ("Atende online?", "Sim. Atendo por vídeo pessoas de todo o Brasil e brasileiros que moram no exterior. A sessão online segue o mesmo formato da presencial."),
    ("Quais são os horários?", "Atendo de segunda a sexta, das 8h às 18h, presencial ou online, sempre com horário marcado. O dia e a hora são combinados pelo WhatsApp."),
    ("Qual o valor da consulta?", "Os valores são passados pelo WhatsApp. O pagamento pode ser por Pix, dinheiro ou transferência, e há desconto para IPE Saúde e Unimed."),
    ("Preciso de psiquiatra também?", "Depende do caso. Em alguns quadros, como TOC e depressão, o tratamento costuma funcionar melhor com terapia e acompanhamento psiquiátrico juntos. Se for indicado, eu converso com você sobre isso."),
]

def pic(name, alt, w, h, cls="", lazy=True):
    ld = ' loading="lazy" decoding="async"' if lazy else ''
    return (f'<picture class="{cls}"><source srcset="/{name}.webp" type="image/webp">'
            f'<img src="/{name}.jpg" alt="{alt}" width="{w}" height="{h}"{ld}></picture>')

FOTO_HTML = (f'  <figure class="foto">{pic("bruna", "Bruna Almeida, psicóloga, sorrindo, em foto preto e branco", 800, 1000)}</figure>\n' if FOTO else "")
SOBRE_CLS = "sobre" if FOTO else "sobre sem-foto"

home = f'''
<section class="hero"><div class="wrap">
  <h1>Bruna Almeida, psicóloga em Rio Grande</h1>
  <p class="frase">Todo comportamento tem uma função.</p>
  <div class="hero-pe">
    <p class="lead">Atendo adultos no Centro de Rio Grande e por vídeo, para todo o Brasil e brasileiros no exterior. Terapia comportamental e ACT para ansiedade, TOC, depressão e dificuldades nas relações.</p>
    {wa_btn()}
  </div>
</div>{RAIL}</section>

<section class="block" id="sobre"><div class="wrap {SOBRE_CLS}">
  <div class="sobre-texto">
    <h2>Como eu trabalho</h2>
    <p>Sou psicóloga comportamental há cerca de 12 anos. A frase lá em cima resume o jeito como eu olho para o sofrimento: o que você faz, sente e pensa acontece num contexto, e tem uma razão de ser. Por isso as primeiras sessões são para entender em que situações o sofrimento aparece e o que faz ele se manter.</p>
    <p>Com isso em mãos, trabalhamos formas mais saudáveis de lidar com o que você sente. O objetivo é que, com o tempo, você consiga observar e cuidar de si mesmo sem depender da terapia. Cada caso pede um plano próprio. Não existe receita pronta.</p>
    <p class="mais"><a href="/terapia-comportamental-rio-grande">O que é terapia comportamental</a></p>
  </div>
{FOTO_HTML}</div></section>

<section class="block temas"><div class="wrap">
  <h2>O que eu atendo</h2>
  <p class="intro">Adultos, homens e mulheres. Não atendo crianças nem casos de psicose.</p>
  <ul class="linhas">
    <li><a href="/toc-rio-grande"><b>TOC</b><span>Pensamentos que se repetem, rituais de contagem, verificação ou limpeza, arrancar cabelo, coçar a pele até ferir.</span></a></li>
    <li><a href="/ansiedade-depressao-rio-grande#ansiedade"><b>Ansiedade</b><span>Preocupação o tempo todo, crises de pânico, medo de sentir medo, fobias.</span></a></li>
    <li><a href="/ansiedade-depressao-rio-grande#depressao"><b>Depressão</b><span>Desânimo, falta de interesse pelas coisas, cansaço e alterações de humor.</span></a></li>
    <li><a href="/ansiedade-depressao-rio-grande#relacoes"><b>Relações sociais</b><span>Medo de julgamento, dificuldade de se colocar, conflitos que se repetem.</span></a></li>
  </ul>
</div></section>

<section class="block act"><div class="wrap act-grid">
  <h2>Por que ACT</h2>
  <div>
    <p>Sou especialista em Terapia de Aceitação e Compromisso. Na ACT, o problema não são os pensamentos ou as emoções em si. O sofrimento cresce quando tratamos o que pensamos como verdade absoluta, e quando gastamos energia tentando controlar ou fugir de tudo que incomoda.</p>
    <p>Na terapia você aprende a perceber os pensamentos de outro jeito e a fazer escolhas a partir dos seus valores. Uso também mindfulness, principalmente na ansiedade.</p>
    <p class="mais"><a href="/terapia-act-rio-grande">Entender melhor a ACT</a></p>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <h2>Formação</h2>
  <dl class="cv">
    <dt>Psicologia</dt><dd>Universidade Federal do Rio Grande (FURG)</dd>
    <dt>Mestrado em Sociologia</dt><dd>Universidade Federal de Pelotas (UFPel)</dd>
    <dt>Especialização em ACT</dt><dd>Terapia de Aceitação e Compromisso</dd>
    <dt>Formação em FAP</dt><dd>Psicoterapia Analítica Funcional, Instituto CECONTE</dd>
    <dt>Docência</dt><dd>Professora do curso de Psicologia da Faculdade Anhanguera, em Rio Grande</dd>
  </dl>
  <p class="aval"><a href="{DOCTORALIA}" target="_blank" rel="noopener">Nota 5,0 em 31 avaliações no Doctoralia</a></p>
</div></section>

<section class="block formas"><div class="wrap">
  <h2>Onde e como</h2>
  <div class="tres">
    <div><h3>No consultório</h3><p>{ADDR}. Recebo também quem vem do Cassino e de São José do Norte.</p></div>
    <div><h3>Online</h3><p>Por vídeo, para qualquer cidade do Brasil e para brasileiros no exterior. <a href="/atendimento-online">Como funciona</a></p></div>
    <div><h3>IPE Saúde e Unimed</h3><p>O atendimento é particular, com desconto para quem tem esses planos. Emito nota fiscal para reembolso. <a href="/ipe-saude">Como funciona</a></p></div>
  </div>
  <p class="nota">Sessões individuais de 50 minutos. Atendimento de segunda a sexta, das 8h às 18h, com horário marcado. Os valores são passados pelo WhatsApp.</p>
</div></section>

<section class="block"><div class="wrap">
  <h2>Como agendar</h2>
  <ol class="steps">
    <li><h3>Me chame no WhatsApp</h3><p>Diga se prefere presencial ou online e se tem IPE Saúde ou Unimed.</p></li>
    <li><h3>Combinamos o horário</h3><p>Atendo de segunda a sexta, das 8h às 18h. Vemos juntos o melhor dia.</p></li>
    <li><h3>Primeira consulta</h3><p>Conversamos sobre o que trouxe você até aqui. São 50 minutos, no consultório ou por vídeo.</p></li>
  </ol>
</div></section>

<section class="block consultorio"><div class="wrap">
  <h2>O consultório</h2>
  <p class="intro">Um espaço reservado no Centro de Rio Grande, no Edifício Le Grand.</p>
  <div class="fotos-consultorio">
    {pic("consultorio-poltronas", "Duas poltronas claras frente a frente, com uma mesinha e plantas, na sala de atendimento", 1400, 1050, "f-larga")}
    {pic("consultorio-estante", "Estante de madeira com livros e plantas dividindo a sala do consultório", 840, 1050, "f-alta")}
  </div>
  <div class="mapa-grid">
    <div class="map"><iframe title="Mapa do consultório" loading="lazy" src="https://www.google.com/maps?q={MAPS_Q}&output=embed"></iframe></div>
    <div>
      <h3>Endereço</h3>
      <p>Edifício Le Grand, sala 905<br>Rua Zalony, 160, Centro<br>Rio Grande/RS</p>
      <p>{HORARIO}, com horário marcado.</p>
      <p><a href="https://www.google.com/maps?q={MAPS_Q}" target="_blank" rel="noopener">Abrir no Google Maps</a></p>
    </div>
  </div>
</div></section>

<section class="block"><div class="wrap estreito">
  <h2>Perguntas frequentes</h2>
  {faq_html(HOME_FAQ)}
</div></section>
{cta_band("Vamos conversar?", "Me chame no WhatsApp para tirar dúvidas ou marcar a primeira consulta.")}
'''

TC_FAQ = [
    ("Terapia comportamental e TCC são a mesma coisa?", "Não exatamente, mas são da mesma família. A TCC (terapia cognitivo-comportamental) dá mais peso aos pensamentos. A terapia comportamental, que é a minha formação, olha para a função de cada comportamento no contexto da vida da pessoa. A ACT, que eu também uso, é uma das terapias da terceira geração dessa família."),
    ("Quanto tempo dura a terapia?", "Não tem resposta única. Depende do que você está vivendo e dos seus objetivos. Na primeira consulta a gente conversa sobre isso."),
    ("Tem tarefa para fazer em casa?", "Às vezes, sim. Combinamos exercícios e observações para o dia a dia, porque a mudança acontece na sua rotina e não só na sessão."),
    ("Atende online?", "Sim. Atendo por vídeo pessoas de todo o Brasil e brasileiros no exterior, com o mesmo formato da sessão presencial."),
]

tc = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › Terapia comportamental</div>
  <h1>Psicóloga comportamental em Rio Grande</h1>
  <p class="lead">Trabalho com terapia comportamental (análise do comportamento) e Terapia de Aceitação e Compromisso (ACT). Atendo adultos no Centro de Rio Grande e online.</p>
  <div style="margin-top:24px">{wa_btn("Agendar uma consulta")}</div>
</div></section>
<section class="block" style="padding-top:48px"><div class="wrap prose">
  <h2>O que é terapia comportamental</h2>
  <p>A terapia comportamental parte de uma ideia simples: todo comportamento tem uma função. O que você faz, sente e pensa acontece dentro de um contexto, e é esse contexto que a gente procura entender juntos.</p>
  <p>Nas primeiras sessões fazemos o que se chama de análise funcional: em que situações o sofrimento aparece, o que vem antes, o que vem depois e o que faz ele se manter. A partir disso montamos um plano para o seu caso. Não existe uma resposta pronta, e essa é uma das riquezas das terapias comportamentais.</p>
  <h2>E a TCC?</h2>
  <p>Muita gente procura por "psicóloga TCC". A TCC, terapia cognitivo-comportamental, é parente próxima da terapia comportamental. As duas têm base em pesquisa, são focadas no presente e trabalham com objetivos combinados entre paciente e psicóloga.</p>
  <p>A minha formação é em terapia comportamental, com especialização em ACT, que faz parte da chamada terceira geração das terapias comportamentais. Se você estava buscando TCC, vale conversar: na primeira consulta eu explico como trabalho e vemos se faz sentido para você.</p>
  <h2>Como é na prática</h2>
  <ul class="list">
    <li>Sessões individuais de 50 minutos, presenciais ou por vídeo</li>
    <li>Objetivos definidos junto com você</li>
    <li>Exercícios e observações para o dia a dia, quando fizer sentido</li>
    <li>O objetivo é que, com o tempo, você consiga ser seu próprio terapeuta</li>
  </ul>
  <h2>Para quem é</h2>
  <p>Atendo adultos, homens e mulheres, com ansiedade, TOC, depressão e dificuldades nas relações sociais. Não atendo crianças nem casos de psicose.</p>
  <h2>Perguntas frequentes</h2>
  {faq_html(TC_FAQ)}
</div></section>
{cta_band("Quer começar a terapia?", "Me chame no WhatsApp. Atendo no Centro de Rio Grande e online para todo o Brasil.")}
'''

ACT_FAQ = [
    ("O que é a Terapia de Aceitação e Compromisso?", "É uma terapia que faz parte das terapias comportamentais contextuais. Ela ajuda a pessoa a se relacionar de outro jeito com pensamentos e emoções difíceis e a agir de acordo com o que é importante para ela."),
    ("ACT é TCC?", "A ACT é considerada uma das terapias da terceira geração das terapias comportamentais e cognitivo-comportamentais. Ela tem base em pesquisa e muitos pontos em comum com a TCC, com um foco maior na relação com os pensamentos do que em mudar o conteúdo deles."),
    ("A ACT ajuda com ansiedade?", "Sim. Muita gente sofre com o medo de sentir ansiedade, e isso costuma acontecer quando lidamos com as nossas emoções de forma punitiva. A ACT tem muito a ajudar nesse processo."),
    ("ACT serve para TOC?", "Sim. No TOC, o sofrimento aumenta quando a pessoa se prende aos pensamentos obsessivos e tenta eliminá-los a todo custo. A ACT trabalha justamente essa relação com os pensamentos."),
    ("Quanto tempo dura a terapia?", "Não tem resposta única. Depende do que você está vivendo e dos seus objetivos. Na primeira consulta a gente conversa sobre isso."),
]

act = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › ACT</div>
  <h1>Terapia de Aceitação e Compromisso (ACT) em Rio Grande</h1>
  <p class="lead">Sou especialista em ACT e uso essa abordagem como base dos meus atendimentos, presenciais no Centro de Rio Grande e online.</p>
  <div style="margin-top:24px">{wa_btn("Agendar uma consulta")}</div>
</div></section>
<section class="block" style="padding-top:48px"><div class="wrap prose">
  <h2>O que é a ACT</h2>
  <p>A ACT (Terapia de Aceitação e Compromisso) faz parte das terapias comportamentais contextuais. Ela parte da ideia de que o problema não são os pensamentos ou as emoções em si.</p>
  <p>O sofrimento aumenta por dois caminhos principais:</p>
  <ul class="list">
    <li><b>Fusão com os pensamentos:</b> quando a gente trata o que pensa como uma verdade absoluta e deixa isso decidir o que faz.</li>
    <li><b>Esquiva experiencial:</b> quando a gente tenta o tempo todo controlar, evitar ou eliminar qualquer desconforto.</li>
  </ul>
  <p>Na terapia você aprende a perceber os pensamentos como pensamentos, a abrir espaço para emoções difíceis e a fazer escolhas a partir dos seus valores.</p>
  <h2>Como é na prática</h2>
  <p>As sessões duram 50 minutos. Junto com a ACT uso a análise funcional, da <a href="/terapia-comportamental-rio-grande">terapia comportamental</a>: buscamos entender a função de cada comportamento, em que situações ele aparece e o que mantém o sofrimento.</p>
  <p>Também tenho formação em Psicoterapia Analítica Funcional (FAP), que olha para a própria relação entre paciente e psicóloga como espaço de mudança, e uso mindfulness.</p>
  <h2>Para quem é indicada</h2>
  <p>Atendo com ACT adultos com ansiedade, TOC, depressão e dificuldades nas relações sociais.</p>
  <h2>Perguntas frequentes</h2>
  {faq_html(ACT_FAQ)}
</div></section>
{cta_band("Quer saber se a ACT faz sentido para você?", "Me chame no WhatsApp. Atendo no Centro de Rio Grande e online para todo o Brasil.")}
'''

TOC_FAQ = [
    ("TOC tem tratamento?", "Sim. O TOC é tratável com terapia comportamental e, quando indicado, com acompanhamento psiquiátrico. Não tratar pode fazer os sintomas piorarem com o tempo."),
    ("Pensamentos intrusivos de conteúdo sexual ou agressivo são TOC?", "Esse tema é comum no TOC. Para saber se é o seu caso, é preciso uma avaliação individual, olhando também o quanto isso atrapalha a sua rotina."),
    ("Contar coisas o tempo todo pode ser TOC?", "Pode. A contagem é um ritual comum. Cada pessoa expressa os sintomas de um jeito, por isso a avaliação é individual."),
    ("Arrancar cabelo ou coçar a pele até ferir tem a ver com TOC?", "Arrancar o cabelo pode ser tricotilomania, que é do mesmo grupo do TOC. Coçar a pele até ferir também costuma vir junto com pensamentos obsessivos. Os dois são tratáveis com terapia comportamental."),
    ("Preciso tomar remédio?", "Nem sempre. Em muitos casos de TOC o melhor resultado vem de terapia e acompanhamento psiquiátrico juntos. Se for o seu caso, conversamos sobre isso."),
    ("Dá para tratar TOC online?", "Sim. Atendo por vídeo pessoas de todo o Brasil e brasileiros no exterior, com o mesmo formato da sessão presencial."),
]

toc = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › TOC</div>
  <h1>Tratamento para TOC em Rio Grande</h1>
  <p class="lead">O TOC é um dos temas com que mais trabalho. É um quadro tratável com terapia comportamental, no consultório no Centro de Rio Grande ou online.</p>
  <div style="margin-top:24px">{wa_btn("Agendar uma consulta")}</div>
</div></section>
<section class="block" style="padding-top:48px"><div class="wrap prose">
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
{cta_band("Quer conversar sobre o que você está vivendo?", "Me chame no WhatsApp. Atendo no Centro de Rio Grande e online, com desconto para IPE Saúde e Unimed.")}
'''

DEM_FAQ = [
    ("Preciso estar em crise para começar terapia?", "Não. Muitas pessoas procuram terapia para entender melhor o que sentem, prevenir que algo piore ou passar por uma fase de mudança com mais apoio."),
    ("Você atende crianças ou adolescentes?", "Não. Meu atendimento é para adultos, homens e mulheres, a maioria entre 20 e 40 e poucos anos. Também não atendo casos de psicose."),
    ("A terapia substitui o acompanhamento psiquiátrico?", "Não. Quando há indicação de medicação, a terapia caminha junto com o acompanhamento médico, e posso conversar com o seu psiquiatra se você quiser."),
]

def dem_section(id_, title, text, items):
    li = "".join(f"<li>{i}</li>" for i in items)
    return f'''<div class="card" id="{id_}" style="margin-bottom:20px">
  <h2 style="font-size:1.8rem">{title}</h2>
  <p style="color:var(--ink)">{text}</p>
  <ul class="tags">{li}</ul>
</div>'''

dem = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › O que eu atendo</div>
  <h1>Terapia para ansiedade, TOC, depressão e relações em Rio Grande</h1>
  <p class="lead">Atendo adultos no Centro de Rio Grande e online. Veja os temas mais comuns na clínica e como a terapia comportamental e a ACT podem ajudar.</p>
  <div style="margin-top:24px">{wa_btn()}</div>
</div></section>
<section class="block" style="padding-top:48px"><div class="wrap estreito">
{dem_section("ansiedade", "Ansiedade, pânico e fobias", "Quando a preocupação toma conta, o corpo reage: coração acelerado, falta de ar, tensão, dificuldade para dormir. Na terapia você entende o que alimenta a ansiedade e aprende a agir mesmo quando ela aparece, sem deixar que ela decida por você.", ["Transtorno de ansiedade", "Ataques de pânico", "Agorafobia", "Fobias", "Mindfulness"])}
{dem_section("toc", "TOC e pensamentos obsessivos", "Pensamentos intrusivos e rituais que consomem tempo. É um quadro tratável com terapia comportamental. <a href=\"/toc-rio-grande\">Leia mais sobre TOC</a>.", ["TOC", "Tricotilomania", "Escoriação"])}
{dem_section("depressao", "Depressão e alterações de humor", "Desânimo, perda de interesse, cansaço e a sensação de que nada vai mudar. A terapia ajuda a retomar aos poucos atividades com sentido e a lidar com pensamentos que puxam para baixo.", ["Depressão", "Distimia", "Alterações do humor"])}
{dem_section("relacoes", "Relações sociais", "Dificuldade para se colocar, medo de julgamento, conflitos que se repetem. Trabalhamos habilidades sociais na prática, para você se relacionar com mais segurança.", ["Fobia social", "Habilidades sociais", "Conflitos de relacionamento"])}
<div class="who"><p><b>Para quem é o atendimento:</b> adultos, homens e mulheres. Não atendo crianças nem casos de psicose.</p></div>
<p class="callout">Se você está em risco ou pensando em se machucar agora, ligue para o CVV no 188 (24 horas, gratuito) ou procure o SAMU (192). A terapia é um acompanhamento contínuo e não substitui o atendimento de urgência.</p>
<h2 style="margin-top:40px">Dúvidas comuns</h2>
{faq_html(DEM_FAQ)}
</div></section>
{cta_band()}
'''

ON_FAQ = [
    ("Como funciona a sessão online?", "É uma chamada de vídeo de 50 minutos, no mesmo formato da sessão presencial. Antes da sessão você recebe o link da chamada pelo WhatsApp. Basta um celular ou computador com câmera e internet."),
    ("Quais são os horários?", "De segunda a sexta, das 8h às 18h (horário de Brasília), com horário marcado."),
    ("Moro fora de Rio Grande. Posso fazer terapia com você?", "Sim. Atendo por vídeo pessoas de qualquer cidade do Brasil."),
    ("Moro fora do Brasil. Posso fazer terapia online?", "Sim. Atendo brasileiros que moram no exterior, em português. Os horários seguem o horário de Brasília, de segunda a sexta, das 8h às 18h, e escolhemos juntos o que encaixa no seu fuso."),
    ("Recebo nota fiscal?", "Sim. Emito nota fiscal eletrônica, que você pode usar para pedir reembolso se o seu plano oferecer."),
]

online = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › Online</div>
  <h1>Psicóloga online para todo o Brasil e brasileiros no exterior</h1>
  <p class="lead">Terapia por vídeo, de onde você estiver. Se preferir, também atendo presencialmente no Centro de Rio Grande/RS.</p>
  <div style="margin-top:24px">{wa_btn()}</div>
</div></section>
<section class="block" style="padding-top:48px"><div class="wrap">
  <div class="formats" style="grid-template-columns:1fr 1fr">
    <div class="format">
      <span class="sub">Por vídeo</span><h3>Online</h3>
      <p style="color:var(--ink);margin-bottom:12px">Mesma estrutura e cuidado das sessões presenciais, com 50 minutos.</p>
      <ul class="checks">
        <li>Para adultos em todo o Brasil</li>
        <li>Para brasileiros que moram no exterior</li>
        <li>Sem deslocamento, bom para rotinas corridas</li>
      </ul>
    </div>
    <div class="format">
      <span class="sub">Rio Grande</span><h3>No consultório</h3>
      <p style="color:var(--ink);margin-bottom:12px">{ADDR}.</p>
      <ul class="checks">
        <li>Perto de quem trabalha ou mora no Centro</li>
        <li>Opção para quem vem do Cassino ou de São José do Norte</li>
        <li>Segunda a sexta, das 8h às 18h</li>
      </ul>
    </div>
  </div>
  <div class="estreito-bloco" style="margin-top:56px">
    <h2>Dicas para a sessão online</h2>
    <ul class="checks">
      <li>Escolha um lugar onde ninguém possa ouvir a conversa.</li>
      <li>Use fone de ouvido, se possível.</li>
      <li>Deixe o celular carregado ou ligado na tomada.</li>
      <li>Entre alguns minutos antes para testar câmera e microfone.</li>
    </ul>
    <h2 style="margin-top:44px">Perguntas frequentes</h2>
    {faq_html(ON_FAQ)}
  </div>
</div></section>
{cta_band()}
'''

IPE_FAQ = [
    ("Você atende pelo convênio do IPE Saúde?", "O atendimento é particular, mas quem tem IPE Saúde paga um valor com desconto. Emito nota fiscal eletrônica, que você pode usar para pedir reembolso se o seu plano oferecer."),
    ("E quem tem Unimed?", "Vale o mesmo: atendimento particular com desconto e nota fiscal para você solicitar reembolso, se o seu plano cobrir."),
    ("Quanto é o desconto?", "Os valores são passados pelo WhatsApp. É só dizer qual plano você tem."),
    ("Consigo reembolso do valor?", "Depende das regras do seu plano. A nota fiscal é o documento que os planos costumam pedir. Antes de começar, confirme com o seu plano se ele reembolsa psicoterapia e quanto."),
]

ipe = f'''
<section class="page-head"><div class="wrap">
  <div class="crumbs"><a href="/">Início</a> › IPE e Unimed</div>
  <h1>Psicóloga em Rio Grande com desconto para IPE Saúde e Unimed</h1>
  <p class="lead">Tem IPE Saúde ou Unimed? O atendimento é particular, com valor especial para quem tem esses planos e nota fiscal para você pedir reembolso.</p>
  <div style="margin-top:24px">{wa_btn("Perguntar sobre o desconto")}</div>
</div></section>
<section class="block" style="padding-top:48px"><div class="wrap prose">
  <h2>Como funciona</h2>
  <ol class="steps" style="grid-template-columns:1fr">
    <li><h3>Fale comigo</h3><p>Pelo WhatsApp, diga que tem IPE Saúde ou Unimed. Eu passo o valor com desconto.</p></li>
    <li><h3>Faça a consulta</h3><p>No consultório no Centro de Rio Grande ou online, com 50 minutos.</p></li>
    <li><h3>Receba a nota fiscal</h3><p>Emito nota fiscal eletrônica. Se o seu plano reembolsar psicoterapia, é com ela que você faz o pedido.</p></li>
  </ol>
  <h2>Terapia comportamental e ACT</h2>
  <p>Quem tem IPE Saúde ou Unimed recebe a mesma terapia que ofereço a todos: <a href="/terapia-comportamental-rio-grande">terapia comportamental</a> com base na <a href="/terapia-act-rio-grande">ACT</a>, para ansiedade, TOC, depressão e dificuldades nas relações.</p>
  <h2>Perguntas frequentes</h2>
  {faq_html(IPE_FAQ)}
</div></section>
{cta_band("Tem IPE Saúde ou Unimed?", "Mande uma mensagem e eu passo o valor com desconto.")}
'''

PAGES = [
    ("/", "index.html",
     "Psicóloga em Rio Grande/RS | Bruna Almeida, terapia comportamental e ACT",
     "Psicóloga em Rio Grande/RS. Terapia comportamental e ACT para adultos com ansiedade, TOC e depressão. Presencial no Centro e online. Desconto para IPE Saúde e Unimed. CRP 07/24504.",
     home, [schema_business(), schema_person(), schema_faq(HOME_FAQ)], None),
    ("/terapia-comportamental-rio-grande", "terapia-comportamental-rio-grande.html",
     "Psicóloga comportamental em Rio Grande/RS | Terapia comportamental e TCC",
     "Psicóloga comportamental em Rio Grande/RS. Entenda a terapia comportamental, a relação com a TCC e como são as sessões. Presencial no Centro e online.",
     tc, [schema_business(), schema_faq(TC_FAQ)], "Terapia comportamental"),
    ("/terapia-act-rio-grande", "terapia-act-rio-grande.html",
     "Terapia ACT em Rio Grande/RS | Psicóloga Bruna Almeida",
     "Terapia de Aceitação e Compromisso (ACT) em Rio Grande com a psicóloga Bruna Almeida, especialista em ACT. Presencial no Centro e online.",
     act, [schema_business(), schema_faq(ACT_FAQ)], "ACT"),
    ("/toc-rio-grande", "toc-rio-grande.html",
     "Tratamento para TOC em Rio Grande/RS | Psicóloga Bruna Almeida",
     "Psicóloga em Rio Grande que trata TOC com terapia comportamental e ACT. Pensamentos intrusivos, rituais, tricotilomania. Presencial e online.",
     toc, [schema_business(), schema_faq(TOC_FAQ)], "TOC"),
    ("/ansiedade-depressao-rio-grande", "ansiedade-depressao-rio-grande.html",
     "Psicóloga para ansiedade, TOC e depressão em Rio Grande | Bruna Almeida",
     "Terapia para ansiedade, pânico, TOC, depressão e relações sociais em Rio Grande/RS. Psicóloga para adultos, presencial e online.",
     dem, [schema_business(), schema_faq(DEM_FAQ)], "O que eu atendo"),
    ("/atendimento-online", "atendimento-online.html",
     "Psicóloga online para todo o Brasil e exterior | Bruna Almeida",
     "Terapia online com psicóloga comportamental para todo o Brasil e brasileiros no exterior, ou presencial no Centro de Rio Grande/RS. CRP 07/24504.",
     online, [schema_business(), schema_faq([(q, a) for q, a in ON_FAQ if "[" not in a])], "Online"),
    ("/ipe-saude", "ipe-saude.html",
     "Psicólogo IPE em Rio Grande/RS: desconto para IPE Saúde e Unimed | Bruna Almeida",
     "Psicóloga em Rio Grande/RS com desconto para quem tem IPE Saúde ou Unimed. Nota fiscal para reembolso. Terapia comportamental e ACT para adultos.",
     ipe, [schema_business(), schema_faq([(q, a) for q, a in IPE_FAQ if "[" not in a])], "IPE e Unimed"),
]

# ---------------------------------------------------------------- landing pages do Google Ads
# Uma página por intenção de busca. Sem menu e sem links que tirem a pessoa da página:
# o único caminho é o WhatsApp (no topo, no meio e no fim). Sempre noindex e fora do sitemap,
# para não competir com as páginas de conteúdo no Google orgânico.

CONFIANCA = [
    ("12 anos", "de clínica como psicóloga comportamental"),
    ("5,0", "de nota em 31 avaliações no Doctoralia"),
    ("CRP 07/24504", "registro no Conselho Regional de Psicologia do RS"),
]

def lp_body(tema, kicker, h1, lead, ajuda_titulo, ajuda_texto, itens, faqs, cta_titulo, botao="Agendar pelo WhatsApp"):
    link = wa_link(tema)
    li = "".join(f"<li>{i}</li>" for i in itens)
    conf = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in CONFIANCA)
    return f'''
<section class="page-head lp-head"><div class="wrap">
  <p class="lp-kicker">{kicker}</p>
  <h1>{h1}</h1>
  <p class="lead">{lead}</p>
  <div class="lp-acao">{wa_btn(botao, href=link)}<span>{HORARIO}, presencial no Centro de Rio Grande ou online.</span></div>
</div></section>

<section class="lp-confianca"><div class="wrap">{conf}</div></section>

<section class="block"><div class="wrap lp-ajuda">
  <div>
    <h2>{ajuda_titulo}</h2>
    {ajuda_texto}
    <ul class="list">{li}</ul>
  </div>
  <figure class="foto">{pic("bruna", "Bruna Almeida, psicóloga, sorrindo, em foto preto e branco", 800, 1000)}</figure>
</div></section>

<section class="block"><div class="wrap">
  <h2>Como começar</h2>
  <ol class="steps">
    <li><h3>Mande uma mensagem</h3><p>Pelo WhatsApp, diga se prefere presencial ou online. Se tiver IPE Saúde ou Unimed, avise para receber o valor com desconto.</p></li>
    <li><h3>Escolha o horário</h3><p>Atendo de segunda a sexta, das 8h às 18h. Combinamos o dia que funciona para você.</p></li>
    <li><h3>Primeira consulta</h3><p>50 minutos para entender o que está acontecendo e montar um plano para o seu caso.</p></li>
  </ol>
  <div class="lp-meio">{wa_btn(botao, href=link)}</div>
</div></section>

<section class="block consultorio"><div class="wrap">
  <h2>O consultório</h2>
  <p class="intro">Edifício Le Grand, sala 905, Rua Zalony, 160, Centro de Rio Grande. Para quem mora longe, a mesma terapia por vídeo.</p>
  <div class="fotos-consultorio">
    {pic("consultorio-poltronas", "Duas poltronas claras frente a frente, com uma mesinha e plantas, na sala de atendimento", 1400, 1050, "f-larga")}
    {pic("consultorio-estante", "Estante de madeira com livros e plantas dividindo a sala do consultório", 840, 1050, "f-alta")}
  </div>
</div></section>

<section class="block"><div class="wrap estreito">
  <h2>Perguntas frequentes</h2>
  {faq_html(faqs)}
</div></section>

<section class="contato"><div class="wrap">
  <h2>{cta_titulo}</h2>
  <p>Me chame no WhatsApp. {HORARIO_NOTA}</p>
  <a class="fone" href="{link}" target="_blank" rel="noopener">{TEL_FMT}</a>
  <p class="fone-nota">WhatsApp e telefone</p>
</div></section>
'''

def lp_page(path, title, desc, tema, body, faqs):
    link = wa_link(tema)
    head = page(path, title, desc, body, [schema_business(), schema_faq(faqs)])
    # cabeçalho sem menu, rodapé curto, botão flutuante com a mensagem da página
    head = re.sub(r'<header class="site">.*?</header>',
        f'<header class="site lp"><div class="wrap"><span class="brand"><img src="/logo.svg" alt="Bruna Almeida, psicóloga" width="185" height="62"></span>{wa_btn("Agendar", "btn-sm", href=link)}</div></header>',
        head, flags=re.S)
    head = re.sub(r'<footer class="site">.*?</footer>',
        f'''<footer class="site lp"><div class="wrap">
  <p>Bruna Almeida, psicóloga clínica, CRP 07/24504<br>{ADDR}<br>{HORARIO}, com horário marcado</p>
  <div class="legal">Este site não oferece atendimento de urgência. Em situação de crise, ligue para o CVV (188, 24 horas, gratuito) ou procure o SAMU (192) ou a emergência mais próxima.</div>
</div></footer>''', head, flags=re.S)
    head = head.replace(f'<a class="wa-float" href="{WA}"', f'<a class="wa-float" href="{link}"')
    head = head.replace('<meta name="robots" content="index, follow">', '<meta name="robots" content="noindex, follow">')
    return head

LPS = [
    ("/lp/toc", "toc",
     "Tratamento para TOC em Rio Grande/RS | Psicóloga Bruna Almeida",
     "Psicóloga em Rio Grande que trata TOC com terapia comportamental e ACT. Presencial no Centro e online. Agende pelo WhatsApp.",
     dict(kicker="Bruna Almeida, psicóloga em Rio Grande",
          h1="Tratamento para TOC em Rio Grande",
          lead="Pensamentos que não saem da cabeça e rituais que tomam o seu dia têm tratamento. O TOC é um dos temas com que mais trabalho, com terapia comportamental e ACT.",
          ajuda_titulo="Como a terapia ajuda no TOC",
          ajuda_texto="<p>No TOC, o sofrimento cresce quando a pessoa trata os pensamentos obsessivos como verdade e tenta eliminá-los a qualquer custo. Na terapia trabalhamos essa relação com os pensamentos e a redução dos rituais, no seu ritmo. Quando é indicado, o tratamento acontece junto com acompanhamento psiquiátrico.</p><p>Alguns quadros que atendo:</p>",
          itens=["Pensamentos intrusivos, inclusive de conteúdo sexual ou agressivo", "Contagem, verificação, limpeza ou organização repetidas", "Arrancar o cabelo (tricotilomania) ou coçar a pele até ferir", "Demora para começar ou terminar tarefas por causa dos rituais"],
          faqs=[TOC_FAQ[0], TOC_FAQ[1], TOC_FAQ[4], TOC_FAQ[5]],
          cta_titulo="Quer conversar sobre o que você está vivendo?")),
    ("/lp/ansiedade-depressao", "ansiedade",
     "Psicóloga para ansiedade e depressão em Rio Grande/RS | Bruna Almeida",
     "Terapia para ansiedade, pânico e depressão em Rio Grande/RS. Psicóloga comportamental para adultos, presencial no Centro e online.",
     dict(kicker="Bruna Almeida, psicóloga em Rio Grande",
          h1="Psicóloga para ansiedade e depressão em Rio Grande",
          lead="Preocupação o tempo todo, crises de pânico, desânimo que não passa. Atendo adultos com terapia comportamental e ACT, no Centro de Rio Grande ou por vídeo.",
          ajuda_titulo="Como a terapia ajuda",
          ajuda_texto="<p>Nas primeiras sessões a gente entende em que situações o sofrimento aparece e o que faz ele se manter. A partir disso você aprende a agir mesmo quando a ansiedade aparece e a retomar, aos poucos, as coisas que têm sentido para você. Uso também mindfulness, principalmente na ansiedade.</p><p>Atendo, entre outros:</p>",
          itens=["Ansiedade generalizada e preocupação constante", "Ataques de pânico, agorafobia e fobias", "Depressão, desânimo e perda de interesse", "Medo de julgamento e dificuldade nas relações"],
          faqs=[DEM_FAQ[0], HOME_FAQ[0], DEM_FAQ[2], DEM_FAQ[1]],
          cta_titulo="Vamos conversar?")),
    ("/lp/terapia-comportamental", "comportamental",
     "Psicóloga comportamental em Rio Grande/RS | Terapia comportamental e TCC",
     "Procurando TCC em Rio Grande? Terapia comportamental e ACT, da mesma família da TCC, com psicóloga especialista. Presencial e online.",
     dict(kicker="Procurando TCC em Rio Grande?",
          h1="Psicóloga comportamental em Rio Grande",
          lead="Trabalho com terapia comportamental e ACT, abordagens da mesma família da TCC: com base em pesquisa, focadas no presente e com objetivos combinados com você.",
          ajuda_titulo="Como é a terapia comportamental",
          ajuda_texto="<p>Todo comportamento tem uma função. Nas primeiras sessões fazemos a análise funcional: em que situações o sofrimento aparece, o que vem antes, o que vem depois e o que mantém o problema. A partir disso montamos um plano para o seu caso.</p>",
          itens=["Sessões individuais de 50 minutos, presenciais ou por vídeo", "Objetivos definidos junto com você", "Exercícios para o dia a dia, quando fizer sentido", "Para adultos com ansiedade, TOC, depressão e dificuldades nas relações"],
          faqs=[TC_FAQ[0], TC_FAQ[1], TC_FAQ[2], HOME_FAQ[1]],
          cta_titulo="Quer começar a terapia?")),
    ("/lp/act", "act",
     "Terapia ACT em Rio Grande/RS e online | Psicóloga Bruna Almeida",
     "Terapia de Aceitação e Compromisso (ACT) com psicóloga especialista em ACT. Presencial no Centro de Rio Grande e online para todo o Brasil.",
     dict(kicker="Bruna Almeida, especialista em ACT",
          h1="Terapia ACT em Rio Grande e online",
          lead="Sou especialista em Terapia de Aceitação e Compromisso e uso a ACT como base dos meus atendimentos, presenciais no Centro de Rio Grande e por vídeo.",
          ajuda_titulo="O que muda com a ACT",
          ajuda_texto="<p>Na ACT, o problema não são os pensamentos ou as emoções em si. O sofrimento cresce quando tratamos o que pensamos como verdade absoluta e quando gastamos energia tentando fugir de tudo que incomoda. Na terapia você aprende a:</p>",
          itens=["Perceber os pensamentos como pensamentos", "Abrir espaço para emoções difíceis sem ser guiado por elas", "Fazer escolhas a partir dos seus valores", "Usar mindfulness no dia a dia"],
          faqs=[ACT_FAQ[0], ACT_FAQ[1], ACT_FAQ[2], ACT_FAQ[3]],
          cta_titulo="Quer saber se a ACT faz sentido para você?")),
    ("/lp/ipe", "ipe",
     "Psicóloga em Rio Grande com desconto para IPE Saúde e Unimed | Bruna Almeida",
     "Tem IPE Saúde ou Unimed? Atendimento particular com desconto e nota fiscal para reembolso. Psicóloga em Rio Grande/RS, presencial e online.",
     dict(kicker="Para quem tem IPE Saúde ou Unimed",
          h1="Psicóloga em Rio Grande com desconto para IPE Saúde",
          lead="O atendimento é particular, com valor especial para quem tem IPE Saúde ou Unimed e nota fiscal para você pedir reembolso ao seu plano.",
          ajuda_titulo="Como funciona o desconto",
          ajuda_texto="<p>É só avisar pelo WhatsApp qual plano você tem. Eu passo o valor com desconto e, depois de cada consulta, emito a nota fiscal eletrônica. Se o seu plano reembolsar psicoterapia, é com ela que você faz o pedido.</p><p>A terapia é a mesma para todos:</p>",
          itens=["Terapia comportamental e ACT", "Para ansiedade, TOC, depressão e dificuldades nas relações", "Sessões de 50 minutos, no consultório ou por vídeo", "Atendimento para adultos"],
          faqs=IPE_FAQ,
          cta_titulo="Tem IPE Saúde ou Unimed?",
          botao="Perguntar sobre o desconto")),
    ("/lp/online", "online",
     "Psicóloga online para todo o Brasil e exterior | Bruna Almeida",
     "Terapia online com psicóloga comportamental, especialista em ACT. Para todo o Brasil e brasileiros no exterior. Agende pelo WhatsApp.",
     dict(kicker="Terapia por vídeo, de onde você estiver",
          h1="Psicóloga online para todo o Brasil e brasileiros no exterior",
          lead="Sessões por vídeo de 50 minutos, com a mesma estrutura do atendimento presencial. Terapia comportamental e ACT para ansiedade, TOC, depressão e relações.",
          ajuda_titulo="Como funciona",
          ajuda_texto="<p>Antes da sessão você recebe o link da chamada pelo WhatsApp. Basta um celular ou computador com câmera e internet, num lugar onde você possa conversar com privacidade.</p>",
          itens=["Para adultos em qualquer cidade do Brasil", "Para brasileiros que moram no exterior, em português", "Horários de segunda a sexta, das 8h às 18h (Brasília)", "Nota fiscal eletrônica para reembolso, se o seu plano oferecer"],
          faqs=[ON_FAQ[0], ON_FAQ[2], ON_FAQ[1], ON_FAQ[-1]],
          cta_titulo="Vamos começar?")),
]

NOTFOUND = f'''
<section class="page-head"><div class="wrap">
  <h1>Esta página não existe</h1>
  <p class="lead">O endereço pode ter mudado. Volte para o início ou fale comigo pelo WhatsApp.</p>
  <div style="margin-top:24px"><a class="btn btn-wa" href="/">Voltar para o início</a></div>
</div></section>
'''

LOGO_DIR = "/mnt/project-files/marca-bruna/logo-lotus"

def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(ROOT, "src", "style.css"), os.path.join(OUT, "style.css"))
    for src, dst in (("logo-horizontal.svg", "logo.svg"), ("logo-horizontal-escuro.svg", "logo-escuro.svg"), ("favicon.svg", "favicon.svg")):
        shutil.copy(os.path.join(ROOT, "src", dst) if os.path.exists(os.path.join(ROOT, "src", dst)) else os.path.join(LOGO_DIR, src), os.path.join(OUT, dst))
    for f in os.listdir(os.path.join(ROOT, "src")):
        if f.endswith((".jpg", ".webp")):
            shutil.copy(os.path.join(ROOT, "src", f), os.path.join(OUT, f))
    if os.path.exists(os.path.join(ROOT, "src", "og.png")):
        shutil.copy(os.path.join(ROOT, "src", "og.png"), os.path.join(OUT, "og.png"))
    with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as f:
        f.write(page("/404", "Página não encontrada | Bruna Almeida, psicóloga", "Página não encontrada.", NOTFOUND, []))
    for path, fname, title, desc, body, schemas, crumb in PAGES:
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
            html = page(path, title, desc, body, schemas, crumb)
            if path in PAGE_ASSUNTO:
                html = html.replace(WA, wa_link(PAGE_ASSUNTO[path]))
            f.write(html)
    os.makedirs(os.path.join(OUT, "lp"), exist_ok=True)
    for path, tema, title, desc, kw in LPS:
        body = lp_body(tema, **kw)
        with open(os.path.join(OUT, path.lstrip("/") + ".html"), "w", encoding="utf-8") as f:
            f.write(lp_page(path, title, desc, tema, body, kw["faqs"]))
    urls = "".join(f"<url><loc>{DOMAIN}{p[0]}</loc></url>" for p in PAGES)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write("User-agent: *\nDisallow: /\n" if NOINDEX else f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    with open(os.path.join(OUT, "vercel.json"), "w") as f:
        json.dump({"cleanUrls": True, "trailingSlash": False}, f)
    print("ok", len(PAGES), "páginas e", len(LPS), "landing pages")

if __name__ == "__main__":
    main()
