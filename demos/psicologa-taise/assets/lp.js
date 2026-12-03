/* Landing pages: links de WhatsApp com mensagem própria da página, eventos GA4,
   revelação suave e barra fixa no celular. */
(function(){
  "use strict";
  var d=document, root=d.documentElement;
  root.classList.add("js");
  var WA="5562982226820";
  var page=d.body.getAttribute("data-lp")||"lp";
  var waText=d.body.getAttribute("data-wa-text")||"Olá, Taise! Vim pelo site e gostaria de marcar uma primeira conversa.";

  function track(name,params){ if(typeof window.gtag==="function") window.gtag("event",name,params||{}); }
  function where(a){
    if(a.classList.contains("wa")) return "botao_flutuante";
    if(a.closest(".lp-bar")) return "barra_celular";
    var s=a.closest("header,footer,section"); if(!s) return "outro";
    return s.id||s.tagName.toLowerCase();
  }
  d.querySelectorAll("[data-wa]").forEach(function(a){
    a.href="https://wa.me/"+WA+"?text="+encodeURIComponent(waText); a.target="_blank"; a.rel="noopener";
    a.addEventListener("click",function(){
      var p={link_location:where(a),landing_page:page,link_text:(a.getAttribute("aria-label")||a.textContent).trim().slice(0,60)};
      track("whatsapp_click",p);
      track("generate_lead",{method:"whatsapp",landing_page:page});
    });
  });

  var reduce=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var reveals=d.querySelectorAll(".reveal");
  if("IntersectionObserver" in window && !reduce){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target);}});},{rootMargin:"0px 0px -8% 0px",threshold:.05});
    reveals.forEach(function(el){io.observe(el);});
  } else reveals.forEach(function(el){el.classList.add("in");});

  /* Barra do celular aparece depois que o botão do topo sai da tela */
  var bar=d.querySelector(".lp-bar"), heroCta=d.querySelector(".lp-hero .btn");
  if(bar&&heroCta&&"IntersectionObserver" in window){
    new IntersectionObserver(function(es){ bar.classList.toggle("show",!es[0].isIntersecting && es[0].boundingClientRect.top<0); }).observe(heroCta);
  } else if(bar) bar.classList.add("show");

  var y=d.getElementById("year"); if(y) y.textContent=new Date().getFullYear();
})();
