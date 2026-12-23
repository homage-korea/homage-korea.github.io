#!/usr/bin/env python3
"""homagelab.kr 페이지 생성기.
내용 원본: _build/site.json (시즌·소식·인스타) + 이 파일의 본문 조각.
실행: python3 _build/build.py  → 저장소 루트에 index.html, products/, school/, support/, news/ 를 다시 쓴다.
공통 머리말·메뉴·푸터는 여기 한 곳에서만 고친다. 푸터 법적 표시 줄은 지우지 말 것.
"""
import json, html, re, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "_build/site.json").read_text(encoding="utf-8"))
SITE = "https://homagelab.kr"
KAKAO = "https://pf.kakao.com/_fWvhs/chat"
CSSV = S["updated"].replace("-", "")
esc = html.escape

NAV = [("/products/", "Products", "상품"), ("/school/", "For Schools", "단체·기관"),
       ("/support/", "Support", "고객지원"), ("/dosan/", "Free Templates", "무료 도안"), ("/news/", "News", "소식")]

# ── 공통 조각 ──────────────────────────────────────────────
def head(path, title, desc, og_title=None, extra=""):
    url = SITE + path
    og_title = og_title or title
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="오마주 HOMAGE">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/hero.webp">
<meta property="og:image:width" content="1380">
<meta property="og:image:height" content="754">
<meta property="og:image:alt" content="오마주 P67 3D펜으로 만든 작품이 놓인 책상">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/img/hero.webp">
<meta name="theme-color" content="#ffffff">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
<meta name="naver-site-verification" content="a33aa1f14af84358953e6bfedf440f28cb028f40" />
<meta name="google-adsense-account" content="ca-pub-8740563442457290">
<meta name="author" content="오마주 HOMAGE">
<link rel="alternate" hreflang="ko" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<link rel="icon" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/css/site.css?v={CSSV}">
{extra}</head>
<body>
"""

def header(cur):
    items = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{en}</a></li>' for h, en, _ in NAV)
    mitems = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{kr}</a></li>' for h, _, kr in NAV)
    se = S["season"]
    return f"""<div class="notice"><div class="wrap"><span><b>학교·방과후·기관 단체 주문</b> — 본사가 직접 견적 · 서류까지 챙겨 드려요</span><a href="/school/">자세히 보기</a></div></div>
<header>
  <div class="wrap top">
    <a class="logo" href="/" aria-label="오마주 HOMAGE 홈"><img src="/img/mark.png" alt="오마주 HOMAGE" width="258" height="102"></a>
    <nav aria-label="메뉴"><ul>{items}</ul></nav>
    <div class="hbtn"><a class="btn sm" href="/school/">단체 견적</a><a class="btn sm p" href="{KAKAO}">카카오 문의</a></div>
  </div>
  <div class="mnav"><div class="wrap"><ul><li><a href="/"{" aria-current=\"page\"" if cur == "/" else ""}>홈</a></li>{mitems}</ul></div></div>
</header>
<main>
"""

def closing():
    return f"""<section class="closing" id="contact">
  <div class="wrap"><div class="box rv">
    <p class="tag">CONTACT</p>
    <h2>오늘, <span>만들어 볼까요?</span></h2>
    <p>평일 10:00~16:00(점심 12:00~13:00)에 답해 드려요. 카카오 채널이 가장 빨라요.</p>
    <div class="cta"><a class="btn" href="/school/">단체 견적 문의</a><a class="btn p" href="{KAKAO}">카카오 채널 열기</a></div>
    <dl>
      <div><dt>카카오 채널</dt><dd>오마주 고객지원</dd></div>
      <div><dt>대표번호</dt><dd>070-7882-9000</dd></div>
      <div><dt>단체·기관</dt><dd>MD 010-2573-2421</dd></div>
      <div><dt>메일</dt><dd>hlabkor@naver.com</dd></div>
    </dl>
  </div></div>
</section>
"""

FOOTER = """</main>

<footer>
  <div class="wrap row">
    <div class="biz">
      <p><b>오마주 (HOMAGE)</b></p>
      <p>대표자 박종근 · 사업자등록번호 503-24-32098 · <a href="https://www.ftc.go.kr/bizCommPop.do?wrkr_no=5032432098" target="_blank" rel="noopener noreferrer">사업자정보 확인</a></p>
      <details class="more">
        <summary>사업자정보 더보기</summary>
        <div class="in">
          <p>통신판매업 신고번호 제2022-대구북구-1461호 (대구광역시 북구청)</p>
          <p>(41494) 대구광역시 북구 노원로 169, 3층 308호 (노원동3가, 한국안광학산업진흥원)</p>
          <p>대표번호 070-7882-9000 · 이메일 hlabkor@naver.com</p>
          <p>호스팅 제공 GitHub, Inc.</p>
        </div>
      </details>
      <p class="note">이 사이트에서는 결제하지 않습니다. 구매는 네이버 스마트스토어·쿠팡에서 해 주세요.</p>
    </div>
    <img src="/img/logo.png" alt="" width="720" height="102" loading="lazy" decoding="async">
  </div>
</footer>
"""

REVEAL = """<script>
document.documentElement.classList.add('js');
(function(){var els=document.querySelectorAll('.rv');if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('in')});return}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});
els.forEach(function(e,i){e.style.transitionDelay=(i%3)*80+'ms';io.observe(e)})})();
</script>
"""

def ldjson(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=1) + "\n</script>\n"

ORG = {
    "@type": "Organization", "@id": SITE + "/#org", "name": "오마주",
    "alternateName": ["HOMAGE", "오마주 HOMAGE", "오마주랩"], "url": SITE + "/",
    "logo": {"@type": "ImageObject", "url": SITE + "/img/logo.png", "width": 720, "height": 102},
    "image": SITE + "/img/hero.webp",
    "description": "3D펜 P67과 PLA 필라멘트 24색, 미니가습기 호환 필터를 직접 기획해 판매하는 브랜드. 학교·방과후·기관 단체 견적은 본사가 직접 담당합니다.",
    "founder": {"@type": "Person", "name": "박종근"}, "foundingDate": "2013-07-08", "taxID": "503-24-32098",
    "address": {"@type": "PostalAddress", "streetAddress": "노원로 169, 3층 308호 (노원동3가, 한국안광학산업진흥원)",
                "addressLocality": "북구", "addressRegion": "대구광역시", "postalCode": "41494", "addressCountry": "KR"},
    "email": "hlabkor@naver.com", "telephone": "+82-70-7882-9000",
    "contactPoint": [
        {"@type": "ContactPoint", "contactType": "customer support", "telephone": "+82-70-7882-9000",
         "email": "hlabkor@naver.com", "availableLanguage": ["ko"],
         "hoursAvailable": {"@type": "OpeningHoursSpecification",
                            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                            "opens": "10:00", "closes": "16:00"}},
        {"@type": "ContactPoint", "contactType": "sales", "name": "단체·기관 담당 MD",
         "telephone": "+82-10-2573-2421", "email": "hlabkor@naver.com", "availableLanguage": ["ko"]}],
    "sameAs": ["https://blog.naver.com/hlabkor", "https://www.instagram.com/homage.korea/",
               "https://pf.kakao.com/_fWvhs", "https://smartstore.naver.com/omgstore"],
    "knowsAbout": ["3D펜", "오마주 3D펜 P67", "PLA 필라멘트 24색", "3D펜 필라멘트", "미니가습기 호환 필터",
                   "학교·방과후 3D펜 수업", "기관 단체 견적"]}

def page_ld(path, name, extra=None):
    g = [{"@type": "WebPage", "@id": SITE + path + "#webpage", "url": SITE + path, "name": name,
          "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#org"}, "inLanguage": "ko-KR"}]
    if path != "/":
        g.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": name.split(" — ")[0], "item": SITE + path}]})
    return g + (extra or [])

def phead(tag, h1, sub, crumb):
    return f"""<section class="phead">
  <div class="wrap">
    <p class="crumb rv"><a href="/">홈</a> · {esc(crumb)}</p>
    <p class="tag rv">{tag}</p>
    <h1 class="rv">{h1}</h1>
    <p class="sub rv">{sub}</p>
  </div>
</section>
"""

def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    print("wrote", rel, len(text.encode()))

def kdate(d):
    y, m, dd = d.split("-")
    return f"{y}.{m}.{dd}"

# ── 본문 조각 ──────────────────────────────────────────────
PRODUCTS = f"""<div class="prods">
  <article class="prod rv" id="p67">
    <div class="pic"><img src="/img/pens.webp?v=2" alt="오마주 P67 3D펜 퍼플·옐로우·민트·핑크 4색" width="1200" height="900" loading="lazy"></div>
    <div class="body">
      <span class="ptag">3D PEN</span>
      <h3>오마주 3D펜 P67</h3>
      <div class="swatches" aria-label="퍼플·옐로우·민트·핑크"><i style="background:#b9a2e8"></i><i style="background:#f3e37a"></i><i style="background:#7fd8c8"></i><i style="background:#f6b6c8"></i></div>
      <ul>
        <li>PLA 1.75mm 전용, 버튼 한 번으로 출력·정지</li>
        <li>PLA 3색 체험용 포함, 2년 무상 보증</li>
        <li>만 14세 이상 · 5V 2A 이상 어댑터 필수(별도)</li>
      </ul>
      <div class="links"><a class="n" href="https://naver.me/x22UcmRs">네이버 스토어</a><a href="https://link.coupang.com/a/iulPAxEdmm">쿠팡</a></div>
    </div>
  </article>
  <article class="prod rv" id="pla">
    <div class="pic"><img src="/img/pla.webp?v=2" alt="무지개 순서로 놓인 오마주 PLA 필라멘트 24색" width="1032" height="628" loading="lazy"></div>
    <div class="body">
      <span class="ptag">PLA FILAMENT</span>
      <h3>PLA 필라멘트 24색</h3>
      <ul>
        <li>색마다 10m × 24색, 모두 240m</li>
        <li>일반 15색 · 형광 2색 · 투명 7색, 색깔별 포장</li>
        <li>1.75mm PLA 3D펜이면 다른 브랜드도 사용 가능</li>
      </ul>
      <div class="links"><a class="n" href="https://naver.me/F4WKdQ9p">네이버 스토어</a><a href="https://link.coupang.com/a/iulWCCUnVA">쿠팡</a></div>
    </div>
  </article>
  <article class="prod rv" id="filter">
    <div class="pic"><img src="/img/filter.webp" alt="흰색 미니가습기 호환 필터 여러 개" width="920" height="400" loading="lazy"></div>
    <div class="body">
      <span class="ptag">HUMIDIFIER FILTER</span>
      <h3>미니가습기 호환 필터</h3>
      <ul>
        <li>지름 8mm, 길이 150 · 165 · 168 · 200mm</li>
        <li>특정 제품 전용이 아닌 미니가습기 호환형</li>
        <li>맞는 길이를 모르면 사진을 보내 주세요</li>
      </ul>
      <div class="links"><a class="n" href="https://smartstore.naver.com/omgstore/products/12502562835">네이버 스토어</a><a href="https://link.coupang.com/a/jhPPqqijEy">쿠팡</a></div>
    </div>
  </article>
</div>
"""

FAQ = [
    ("3D펜", [
        ("3D펜은 몇 살부터 쓸 수 있나요?", "만 14세 이상 제품이에요. 노즐이 180~210℃까지 올라가기 때문에, 초등학생은 보호자나 선생님이 함께 봐 주셔야 해요. 더 어린 아이에게는 저온 3D펜이 맞습니다."),
        ("충전기(어댑터)가 들어 있나요?", "어댑터는 들어 있지 않아요. <b>5V 2A 이상</b> 어댑터를 펜 1대당 하나씩 준비해 주세요. 멀티 충전기나 듀얼 어댑터에 여러 대를 꽂으면 포트당 2A가 안 돼서 출력이 약해집니다. 어댑터 겉면 OUTPUT 줄에서 5V 2A를 확인해 주세요."),
        ("필라멘트는 따로 사야 하나요?", "P67 세트에 PLA 3색(각 3m)이 들어 있어 받으시면 바로 쓰실 수 있어요. 더 필요하시면 PLA 24색 패키지를 추가로 주문해 주세요."),
        ("다른 브랜드 3D펜에도 오마주 필라멘트를 쓸 수 있나요?", "1.75mm PLA를 쓰는 3D펜이면 대부분 호환됩니다. 다만 PCL 전용 저온펜에는 넣으면 안 돼요 — 굵기가 같아도 녹는 온도가 달라 고장의 원인이 됩니다."),
        ("필라멘트가 안 나와요.", f"대부분 고장이 아니라 펜 안에서 필라멘트가 굳어 막힌 상태예요. <a href=\"/guide/p67/\">사용·자가진단 안내</a>를 따라 하시면 집에서 5분이면 해결되는 경우가 많습니다. 그래도 안 되면 분해하지 마시고 <a href=\"{KAKAO}\">카카오 채널</a>로 알려 주세요."),
    ]),
    ("미니가습기 필터", [
        ("필터 길이를 어떻게 고르나요?", f"쓰시던 필터의 길이를 재서 같은 길이를 고르시면 돼요. 지름 8mm에 길이 150·165·168·200mm가 있고, 길면 가위로 잘라 맞춰 쓰셔도 됩니다. 잘 모르시겠으면 가습기 모델명이나 사진을 <a href=\"{KAKAO}\">카카오 채널</a>로 보내 주세요. 맞는 크기를 확인해 드립니다."),
        ("필터 소재는 안전한가요?", "SGS 인증을 받은 소재로 만들고, 생산은 중국 OEM입니다. 인증서 원본이 필요하시면 성함과 연락처를 적어 <a href=\"mailto:hlabkor@naver.com\">hlabkor@naver.com</a>으로 보내 주시면 전달해 드려요."),
    ]),
    ("구매 · A/S · 서류", [
        ("A/S 기간과 비용은 어떻게 되나요?", "구매일로부터 <b>2년 무상 보증</b>입니다. 구매 후 1개월 안에는 원인을 따지지 않고 왕복 택배비와 부품 교체 비용을 오마주가 부담해 드려요. 그 이후 단순 막힘은 수리비 없이 왕복 택배비만 드시면 됩니다."),
        ("세금계산서를 받을 수 있나요?", "<b>기관·단체 직거래</b>는 전자세금계산서를 발행해 드립니다. <b>네이버 스마트스토어·쿠팡</b>에서 구매하신 건은 결제 증빙을 각 쇼핑몰에서 발급받으셔야 해요. 거래명세서는 오마주가 따로 만들어 드릴 수 있으니 알려 주세요."),
        ("단체 주문은 어떻게 진행하나요?", f"<a href=\"{KAKAO}\">카카오 채널</a>이나 <a href=\"mailto:hlabkor@naver.com\">메일</a>로 기관명·상품·수량·필요하신 날짜를 알려 주시면 견적서를 보내 드려요. 견적서·거래명세서·전자세금계산서·사업자등록증·통장사본까지 갖춰 드립니다. 단체·기관 담당 직통은 010-2573-2421입니다."),
    ]),
]

def faq_html():
    out = ['<div class="qa">']
    for grp, qs in FAQ:
        out.append(f"  <h3>{grp}</h3>")
        for q, a in qs:
            out.append(f"  <details>\n    <summary>{q}</summary>\n    <div class=\"a\"><p>{a}</p></div>\n  </details>")
    out.append("</div>")
    return "\n".join(out)

def faq_ld():
    strip = lambda s: re.sub(r"<[^>]+>", "", s)
    return {"@type": "FAQPage", "@id": SITE + "/support/#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}}
        for _, qs in FAQ for q, a in qs]}

def news_items(n=None, cls="nlist"):
    items = sorted(S["news"], key=lambda x: x["date"], reverse=True)[:n]
    li = []
    for it in items:
        ext = it["href"].startswith("http")
        li.append(f"""  <li class="rv"><a href="{esc(it['href'])}">
    <span class="nd">{kdate(it['date'])}</span><span class="nt">{esc(it['tag'])}</span>
    <b>{esc(it['title'])}</b><p>{esc(it['body'])}</p><em>{'스토어에서 보기' if ext else '자세히'} →</em>
  </a></li>""")
    return f'<ul class="{cls}">\n' + "\n".join(li) + "\n</ul>"

def insta_html(n=6):
    ig = S["instagram"]
    cards = []
    for p in ig["posts"][:n]:
        kind = "reel" if p.get("kind") == "reel" else "p"
        link = f"https://www.instagram.com/{kind}/{p['id']}/"
        cards.append(f"""    <figure class="ig" data-src="https://www.instagram.com/{kind}/{p['id']}/embed/">
      <a class="ig-ph" href="{link}" target="_blank" rel="noopener"><span>▶</span><b>{esc(p.get('note',''))}</b><i>Instagram에서 보기</i></a>
    </figure>""")
    return f"""<section class="blk insta" id="instagram">
  <div class="wrap">
    <div class="shead rv"><p class="tag">INSTAGRAM</p><h2>오늘도 만드는 중</h2><p class="sub">오마주 3D펜으로 만든 작품과 팁을 인스타그램에 올려요.</p></div>
  </div>
  <div class="igrow rv" aria-label="오마주 인스타그램 영상">
{chr(10).join(cards)}
  </div>
  <div class="wrap"><div class="cta rv"><a class="btn p" href="{ig['url']}" target="_blank" rel="noopener">@{ig['handle']} 팔로우</a></div></div>
</section>
"""

INSTA_JS = """<script>
/* 인스타그램 영상: 화면 가까이 오면 그때 공식 임베드를 불러온다(첫 화면을 무겁게 하지 않기 위해). 막혀 있으면 링크 카드가 그대로 남는다 */
(function(){var f=document.querySelectorAll('.ig[data-src]');function load(el){if(el.dataset.done)return;el.dataset.done=1;var i=document.createElement('iframe');i.src=el.dataset.src;i.loading='lazy';i.title='오마주 인스타그램 영상';i.setAttribute('allowtransparency','true');i.setAttribute('scrolling','no');i.onload=function(){el.classList.add('on')};el.appendChild(i)}
if(!('IntersectionObserver' in window)){f.forEach(load);return}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){load(e.target);io.unobserve(e.target)}})},{rootMargin:'400px 400px'});f.forEach(function(e){io.observe(e)})})();
</script>
"""

LIVE_JS = """<script>
/* 살아 있는 첫 화면: 숫자 올라가기, 오늘 날짜 */
(function(){var d=new Date(),w='일월화수목금토'[d.getDay()],t=document.getElementById('today');if(t)t.textContent=(d.getMonth()+1)+'월 '+d.getDate()+'일 '+w+'요일';
var h=d.getHours(),dw=d.getDay(),o=document.getElementById('open');if(o){var on=dw>0&&dw<6&&h>=10&&h<16&&h!==12;o.textContent=on?'지금 상담 가능':'상담 시간 평일 10~16시';o.parentNode.classList.toggle('off',!on)}
var ns=document.querySelectorAll('[data-count]');if(!('IntersectionObserver' in window))return;
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;io.unobserve(e.target);var el=e.target,to=+el.dataset.count,suf=el.dataset.suf||'',t0=null;
if(matchMedia('(prefers-reduced-motion:reduce)').matches){el.textContent=to+suf;return}
function st(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/1200),v=Math.round(to*(1-Math.pow(1-p,3)));el.textContent=v+suf;if(p<1)requestAnimationFrame(st)}requestAnimationFrame(st)})},{threshold:.6});ns.forEach(function(n){io.observe(n)})})();
/* 예전 한 장짜리 주소(#school 등)로 들어오면 새 페이지로 보낸다 */
(function(){var m={'#products':'/products/','#school':'/school/','#help':'/support/','#faq':'/support/#faq'};var h=location.hash;if(m[h])location.replace(m[h])})();
</script>
"""

HAIRLINE = """<script src="/hl/kernel.js"></script>
<script>
/* Hairline(MIT, Lucas Marques) 선 그림을 이 페이지에 올리는 작은 받침. 화면에 보일 때만 스스로 한 바퀴 돌고, 손이 닿으면 손을 따른다. */
window.hairline=function(f){var st=document.getElementById('hl-stage');if(!st)return;HL.inject(document);
st.setAttribute('data-hairline',f.name);st.setAttribute('role','img');st.setAttribute('aria-label','3D펜 끝에서 나온 필라멘트가 선, 면, 벽, 지붕이 되어 작은 집이 완성되는 선 그림');
var svg=HL.mk('svg',{viewBox:'0 0 400 320','aria-hidden':'true'},st),out=document.getElementById('hl-read');
var NM={line:'선',face:'면',roof:'지붕',done:'완성',rest:'그리는 중'};
var read={set textContent(v){out.textContent=NM[v]||(/^wall/.test(v)?'벽 '+v.split(' ')[1]+'층':v)}};f.mount({stage:st,svg:svg,read:read},f.range[1]);
var t=null;if('IntersectionObserver' in window){new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&!t){t=HL.tour(st,f.tour||HL.LAP,function(){})}else if(!e.isIntersecting&&t){t.stop();t=null}})},{threshold:.4}).observe(st)}};
</script>
<script type="module" src="/hl/extrude.js"></script>
"""

# ── 페이지 ──────────────────────────────────────────────
def build_home():
    se = S["season"]
    a1, a2, a3 = se["accent"]
    tick = "".join(f"<span>{esc(t)}</span><i>✦</i>" for t in S["ticker"])
    ld = ldjson({"@context": "https://schema.org", "@graph": [ORG,
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "오마주 HOMAGE 공식 사이트",
         "inLanguage": "ko-KR", "publisher": {"@id": SITE + "/#org"}}] + page_ld("/", "오마주 HOMAGE — 3D펜 · PLA 필라멘트 · 미니가습기 필터")})
    extra = f'<link rel="preload" as="image" href="/img/hero.webp" fetchpriority="high">\n<meta name="keywords" content="오마주,HOMAGE,3D펜,3D펜 P67,PLA 필라멘트,PLA 24색,미니가습기 필터,가습기 호환필터,방과후 3D펜,학교 단체 견적,3D펜 수업">\n<style>:root{{--s1:{a1};--s2:{a2};--s3:{a3}}}</style>\n' + ld
    out = head("/", "오마주 HOMAGE — 3D펜 · PLA 필라멘트 · 미니가습기 필터",
               "오마주(HOMAGE) 공식 사이트. 3D펜 P67, PLA 필라멘트 24색, 미니가습기 호환 필터. 학교·방과후·기관 단체 견적은 본사 직접.",
               "오마주 HOMAGE — 만드는 즐거움, 쓰는 편안함", extra)
    out += header("/")
    out += f"""<section class="hero" id="top">
  <div class="wrap">
    <p class="live rv"><span class="dot"></span><span id="today">{esc(se['label'])}</span> · <span id="open">상담 시간 평일 10~16시</span></p>
    <h1 class="rv">Make it. Use it.<br><span class="soft flow">Love it.</span><span class="sr-only"> — 오마주 HOMAGE 공식 사이트. 3D펜 P67, PLA 필라멘트 24색, 미니가습기 호환 필터</span></h1>
    <p class="kr rv">만드는 즐거움, 쓰는 편안함 — 오마주</p>
    <p class="lede rv">손으로 만드는 3D펜과 매일 쓰는 생활 소모품을 직접 기획해요. 구매는 네이버 스마트스토어와 쿠팡에서, 상담과 A/S는 본사가 직접 도와드려요.</p>
    <div class="cta rv"><a class="btn" href="/school/">단체 견적 문의</a><a class="btn p" href="/products/">상품 보기</a></div>
  </div>
  <div class="wrap">
    <div class="stage rv">
      <img src="/img/hero.webp" alt="오마주 P67 3D펜으로 만든 집·하트·별·안경 작품이 놓인 책상" width="1380" height="754" fetchpriority="high" decoding="async">
      <span class="chip b float"><i></i>{esc(se['label'])}</span>
      <span class="chip a float d2"><i></i>2년 무상 보증</span>
    </div>
  </div>
</section>

<div class="ticker" aria-label="오마주 소식 띠"><div class="tk">{tick}{tick}</div></div>

<section class="stats" aria-label="오마주 한눈에">
  <div class="wrap"><ul class="rv">
    <li><b data-count="24" data-suf="색">24색</b><span>PLA 필라멘트 색상</span></li>
    <li><b data-count="240" data-suf="m">240m</b><span>24색 패키지 총길이</span></li>
    <li><b data-count="2" data-suf="년">2년</b><span>3D펜 무상 보증</span></li>
    <li><b>본사 직접</b><span>상담 · A/S · 단체 견적</span></li>
  </ul></div>
</section>

<section class="blk season" id="season">
  <div class="wrap"><div class="sbox rv">
    <div class="snow" aria-hidden="true"></div>
    <p class="tag">THIS SEASON · {esc(se['label'])}</p>
    <h2>{esc(se['headline'])}</h2>
    <p class="sub">{esc(se['text'])}</p>
    <div class="cta"><a class="btn p" href="{esc(se['cta_href'])}">{esc(se['cta_label'])}</a></div>
  </div></div>
</section>

<section class="blk draw" id="draw">
  <div class="wrap split">
    <div class="rv">
      <p class="tag">FROM LINE TO SOLID</p>
      <h2>한 줄의 선이<br>집이 되기까지</h2>
      <p class="sub">펜 끝에서 녹아 나온 필라멘트가 선이 되고, 선이 모여 면이 되고, 면이 한 겹씩 쌓여 입체가 돼요. 마지막에 지붕을 얹으면 손바닥만 한 집이 완성돼요.</p>
      <div class="cta" style="justify-content:flex-start"><a class="btn p" href="/guide/p67/">사용법 보기</a></div>
    </div>
    <div class="rv"><div class="figbox">
      <div id="hl-stage" data-hairline-theme="light"></div>
      <span class="read" id="hl-read" aria-hidden="true">그리는 중</span>
    </div>
    <p class="hint">왼쪽에서 오른쪽으로 밀면 선 → 면 → 벽 → 지붕 순서로 만들어져요</p></div>
  </div>
</section>

{insta_html()}
<section class="blk" id="explore">
  <div class="wrap">
    <div class="shead rv"><p class="tag">EXPLORE</p><h2>필요한 곳으로<br>바로 가세요</h2></div>
    <div class="doors">
      <a class="door rv" href="/products/"><div class="pic"><img src="/img/pens.webp?v=2" alt="오마주 P67 3D펜 4색" width="1200" height="900" loading="lazy"></div><div class="body"><p class="tag">PRODUCTS</p><h3>상품 보기</h3><p>3D펜 P67 · PLA 필라멘트 24색 · 미니가습기 호환 필터</p><span class="go">상품으로</span></div></a>
      <a class="door rv" href="/school/"><div class="pic"><img src="/img/pla.webp?v=2" alt="오마주 PLA 필라멘트 24색" width="1032" height="628" loading="lazy"></div><div class="body"><p class="tag">FOR SCHOOLS</p><h3>단체·기관 주문</h3><p>학교 · 방과후 · 기관 수업용 수량 견적과 서류</p><span class="go">견적 안내로</span></div></a>
      <a class="door rv" href="/support/"><div class="pic mk"><b>Help&nbsp;&amp;&nbsp;FAQ</b></div><div class="body"><p class="tag">SUPPORT</p><h3>고객지원</h3><p>사용·자가진단 안내 · A/S 신청 · 자주 묻는 질문</p><span class="go">고객지원으로</span></div></a>
    </div>
  </div>
</section>

<section class="blk news" id="news" style="padding-top:0">
  <div class="wrap">
    <div class="shead rv"><p class="tag">NEWS</p><h2>오마주 소식</h2></div>
    {news_items(3)}
    <div class="cta rv"><a class="btn" href="/news/">소식 전체 보기</a></div>
  </div>
</section>

<section class="blk why">
  <div class="wrap">
    <div class="shead rv"><p class="tag">WHY HOMAGE</p><h2>만들고, 쓰고,<br>끝까지 챙겨요</h2></div>
    <ul>
      <li class="rv"><div class="ic" style="background:#efedff;color:#6a5ae0">M</div><h3>Make — 만드는 즐거움</h3><p>3D펜과 PLA 24색으로 평면에서 입체까지</p></li>
      <li class="rv"><div class="ic" style="background:#e8f2ff;color:#2f63c8">U</div><h3>Use — 쓰는 편안함</h3><p>매일 쓰는 가습기 필터를 맞는 길이로</p></li>
      <li class="rv"><div class="ic" style="background:#e5f6f0;color:#16806f">C</div><h3>Care — 본사 직접 관리</h3><p>상담·A/S·단체 견적을 본사가 직접</p></li>
    </ul>
  </div>
</section>

"""
    out += closing() + FOOTER + HAIRLINE + REVEAL + LIVE_JS + INSTA_JS + "</body>\n</html>\n"
    write("index.html", out)

def build_products():
    path = "/products/"
    ld = ldjson({"@context": "https://schema.org", "@graph": page_ld(path, "상품 — 오마주 HOMAGE")})
    out = head(path, "상품 — 3D펜 P67 · PLA 필라멘트 24색 · 미니가습기 필터 | 오마주 HOMAGE",
               "오마주 3D펜 P67, PLA 필라멘트 24색, 미니가습기 호환 필터. 네이버 스마트스토어·쿠팡 상품 페이지로 바로 이동해요.", None, ld)
    out += header(path)
    out += phead("PRODUCTS", "Our Products", "상품을 누르면 네이버 스마트스토어·쿠팡 상품 페이지로 바로 이동해요.", "상품")
    out += f"""<section class="blk" style="padding-top:0"><div class="wrap">
{PRODUCTS}
</div></section>

<section class="mini"><div class="wrap"><div class="box rv">
  <p class="tag">NOT SURE?</p>
  <h2>어떤 걸 골라야 할지 모르겠다면</h2>
  <p>쓰실 분의 나이, 용도, 가습기 모델명을 알려 주시면 맞는 상품을 골라 드려요.</p>
  <div class="cta"><a class="btn p" href="{KAKAO}">카카오로 물어보기</a><a class="btn" href="/support/#faq">자주 묻는 질문</a></div>
</div></div></section>
"""
    out += FOOTER + REVEAL + "</body>\n</html>\n"
    write("products/index.html", out)

def build_school():
    path = "/school/"
    ld = ldjson({"@context": "https://schema.org", "@graph": page_ld(path, "단체·기관 주문 — 오마주 HOMAGE")})
    out = head(path, "학교·방과후·기관 단체 주문 — 3D펜 단체 견적 | 오마주 HOMAGE",
               "학교·방과후·기관 수업용 3D펜과 PLA 필라멘트 단체 견적. 견적서·거래명세서·전자세금계산서까지 본사가 직접 챙겨 드려요.", None, ld)
    out += header(path)
    out += phead("FOR SCHOOLS &amp; GROUPS", "단체 주문은<br>본사가 직접", "학교·방과후·기관 수업용 수량에 맞춰 견적을 드려요.", "단체·기관 주문")
    out += f"""<section class="blk" style="padding-top:0">
  <div class="wrap split">
    <div class="rv">
      <p class="tag">HOW IT WORKS</p>
      <h2>네 단계면 끝나요</h2>
      <ol class="steps">
        <li><div><b>문의 남기기</b><p>카카오 채널이나 문자로 기관명·상품·수량·필요한 날짜를 알려 주세요.</p></div></li>
        <li><div><b>견적 받기</b><p>수량에 맞춘 견적서와 거래명세서를 보내 드려요.</p></div></li>
        <li><div><b>결제·배송</b><p>계좌이체나 결제 링크로 결제하시면 날짜에 맞춰 보내 드려요.</p></div></li>
        <li><div><b>수업 뒤 A/S</b><p>여러 대를 쓰는 수업도 2년 보증 기준으로 점검해 드려요.</p></div></li>
      </ol>
    </div>
    <div class="card rv">
      <p class="tag">단체/기관 주문</p>
      <h3 style="margin:.2em 0 .8em;font-size:1.25rem;line-height:1.4">교육기관 · 공공기관 · 학원 · 단체<br>대량구매 상담</h3>
      <dl>
        <dt>KC 인증 제품</dt><dd>안전한 제품, 믿을 수 있는 품질</dd>
        <dt>빠른 견적 상담</dt><dd>신속하고 친절한 상담</dd>
        <dt>납품 문의 가능</dt><dd>학교, 도서관, 청소년수련관, 공공기관, 학원 등 다양한 기관 납품 상담이 가능합니다</dd>
        <dt>문자 또는 카카오톡</dt><dd>구매문의 · 견적문의를 남겨주세요<br><b>010-2573-2421</b></dd>
      </dl>
      <div class="cta"><a class="btn p" href="{KAKAO}">카카오톡 문의</a><a class="btn" href="sms:01025732421">문자 보내기</a></div>
    </div>
  </div>
  <div class="wrap">
    <div class="band rv" aria-label="갖춰 드리는 서류">
      <div><b>견적서</b><span>수량별 단가</span></div>
      <div><b>거래명세서</b><span>납품 증빙</span></div>
      <div><b>전자세금계산서</b><span>기관·단체 직거래</span></div>
      <div><b>사업자등록증</b><span>사본</span></div>
      <div><b>통장사본</b><span>계좌이체용</span></div>
    </div>
  </div>
</section>

<section class="blk why" id="class">
  <div class="wrap">
    <div class="shead rv"><p class="tag">FOR CLASS</p><h2>수업에는 이렇게 준비해요</h2><p class="sub">학생 수에 맞춰 펜과 필라멘트, 어댑터를 함께 준비하면 수업이 끊기지 않아요.</p></div>
    <ul>
      <li class="rv"><div class="ic" style="background:#efedff;color:#6a5ae0">1</div><h3>펜 1대에 어댑터 1개</h3><p>5V 2A 이상 어댑터를 펜마다 따로 꽂아 주세요. 멀티탭형 충전기는 출력이 나뉘어 약해져요.</p></li>
      <li class="rv"><div class="ic" style="background:#e8f2ff;color:#2f63c8">2</div><h3>필라멘트는 넉넉히</h3><p>세트의 체험용 3색에 PLA 24색 패키지를 더하면 한 학기 수업도 색을 골라 쓸 수 있어요.</p></li>
      <li class="rv"><div class="ic" style="background:#e5f6f0;color:#16806f">3</div><h3>안전 지도</h3><p>만 14세 이상 제품이에요. 초등 수업은 선생님이 함께 봐 주시고, 끝나면 필라멘트를 빼고 전원을 분리해 주세요.</p></li>
    </ul>
    <div class="cta rv"><a class="btn" href="/products/">상품 보기</a><a class="btn p" href="/guide/p67/">수업 전 사용 안내</a></div>
  </div>
</section>

"""
    out += closing() + FOOTER + REVEAL + "</body>\n</html>\n"
    write("school/index.html", out)

def build_support():
    path = "/support/"
    ld = ldjson({"@context": "https://schema.org", "@graph": page_ld(path, "고객지원 — 오마주 HOMAGE", [faq_ld()])})
    out = head(path, "고객지원 · 자주 묻는 질문 — 3D펜 A/S · 자가진단 | 오마주 HOMAGE",
               "오마주 3D펜 사용·자가진단 안내, A/S 신청, 미니가습기 필터 길이 고르기 등 자주 묻는 질문을 모았어요.", None, ld)
    out += header(path)
    out += phead("SUPPORT", "처음 쓰실 때도,<br>문제가 생겼을 때도", "아래 안내를 먼저 봐 주세요. 그래도 해결되지 않으면 카카오 채널로 알려 주세요.", "고객지원")
    out += f"""<section class="blk" id="help" style="padding-top:0">
  <div class="wrap">
    <div class="two">
      <div class="panel rv">
        <p class="tag">HELP</p><h3>사용 안내 · A/S</h3><p class="sub">3D펜 문제는 대부분 집에서 해결돼요.</p>
        <ul class="list">
          <li><a href="/guide/p67/"><div><b>3D펜 사용·자가진단 안내</b><span>처음 사용 · 표시등 · 막힘 해결 · 오래 쓰는 법</span></div><em>보기 →</em></a></li>
          <li><a href="https://blog.naver.com/hlabkor/223857546416"><div><b>고장 없이 오래 쓰는 법</b><span>사용 후 필라멘트 빼기, 전원 분리</span></div><em>보기 →</em></a></li>
          <li><a href="{KAKAO}"><div><b>A/S 신청</b><span>증상 사진이나 영상을 카카오 채널로 보내 주세요</span></div><em>신청 →</em></a></li>
        </ul>
      </div>
      <div class="panel rv">
        <p class="tag">IDEAS</p><h3>만들기 아이디어</h3><p class="sub">도안과 수업 이야기를 블로그와 인스타그램에 올려요.</p>
        <ul class="list">
          <li><a href="https://blog.naver.com/hlabkor"><div><b>오마주 블로그</b><span>사용법 · 도안 · 수업 이야기</span></div><em>보기 →</em></a></li>
          <li><a href="https://www.instagram.com/homage.korea/"><div><b>Instagram</b><span>@homage.korea</span></div><em>보기 →</em></a></li>
          <li><a href="/links/"><div><b>오마주 링크 모음</b><span>3D펜 구매처·문의를 한 화면에</span></div><em>보기 →</em></a></li>
        </ul>
      </div>
    </div>
  </div>
</section>

<section class="blk faq" id="faq">
  <div class="wrap">
    <div class="shead rv"><p class="tag">FAQ</p><h2>자주 묻는 질문</h2></div>
{faq_html()}
    <p class="faq-ask">여기에 없는 것은 <a href="{KAKAO}">카카오 채널</a>로 물어봐 주세요. 평일 10:00~16:00에 답해 드려요.</p>
  </div>
</section>

"""
    out += closing() + FOOTER + REVEAL + "</body>\n</html>\n"
    write("support/index.html", out)

def build_news():
    path = "/news/"
    ld = ldjson({"@context": "https://schema.org", "@graph": page_ld(path, "소식 — 오마주 HOMAGE")})
    out = head(path, "오마주 소식 — 새 상품 · 공지 · 시즌 소식 | 오마주 HOMAGE",
               "오마주(HOMAGE)의 새 상품, 공지, 시즌 소식을 모았어요.", None, ld)
    out += header(path)
    out += phead("NEWS", "오마주 소식", "새 상품과 공지, 시즌 소식을 이곳에 올려요.", "소식")
    out += f"""<section class="blk news" style="padding-top:0"><div class="wrap">
{news_items()}
</div></section>
"""
    out += insta_html(3) + FOOTER + REVEAL + INSTA_JS + "</body>\n</html>\n"
    write("news/index.html", out)

def build_sitemap():
    d = S["updated"]
    urls = [("/", "weekly", "1.0", True), ("/products/", "monthly", "0.9", False), ("/school/", "monthly", "0.9", False),
            ("/support/", "monthly", "0.8", False), ("/news/", "weekly", "0.7", False),
            ("/guide/p67/", "monthly", "0.8", False), ("/links/", "monthly", "0.5", False),
            ("/dosan/", "weekly", "0.8", False)] + [("/dosan/%s/" % x["slug"], "monthly", "0.7", False) for x in S.get("dosan", [])]
    imgs = """    <image:image><image:loc>https://homagelab.kr/img/hero.webp</image:loc><image:title>오마주 P67 3D펜</image:title></image:image>
    <image:image><image:loc>https://homagelab.kr/img/pens.webp</image:loc><image:title>오마주 3D펜 P67 파스텔 4색</image:title></image:image>
    <image:image><image:loc>https://homagelab.kr/img/pla.webp</image:loc><image:title>오마주 PLA 필라멘트 24색</image:title></image:image>
    <image:image><image:loc>https://homagelab.kr/img/filter.webp</image:loc><image:title>미니가습기 호환 필터</image:title></image:image>
"""
    body = ""
    for u, cf, pr, im in urls:
        body += f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>{cf}</changefreq>\n    <priority>{pr}</priority>\n" + (imgs if im else "") + "  </url>\n"
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + body + "</urlset>\n")

DOSAN_CSS = """<style>
.dgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px}
.dcard{display:block;background:#fff;border:1px solid #eee;border-radius:18px;overflow:hidden;color:inherit;text-decoration:none}
.dcard img{width:100%;display:block;aspect-ratio:600/408;object-fit:cover;background:#f6f6f2}
.dcard .dm{padding:14px 16px}.dcard .dn{font-size:12px;color:#219050;font-weight:700}
.dcard b{display:block;font-size:17px;margin:4px 0}.dcard span{font-size:13px;color:#777}
.dview{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:28px;align-items:start}
.dview img{width:100%;border:1px solid #eee;border-radius:14px;background:#fff}
.dmeta{list-style:none;padding:0;margin:0 0 18px}.dmeta li{padding:8px 0;border-bottom:1px solid #f0f0f0;font-size:15px}
.dmeta li b{display:inline-block;width:84px;color:#555}
.dsteps{padding-left:20px;line-height:1.8}.dnote{font-size:13px;color:#777;margin-top:14px}
.dwarn{color:#c8323c;font-size:14px}
.dbtns{display:flex;flex-direction:column;gap:10px;margin:6px 0 8px}
.dbtn{display:flex;align-items:center;justify-content:center;gap:8px;height:56px;border-radius:14px;font-weight:700;font-size:16px;text-decoration:none}
.dbtn.pdf{background:#219050;color:#fff}.dbtn.img{background:#fff;color:#219050;border:2px solid #219050}
.dhint{font-size:13px;color:#777;margin:2px 0 0}
.dfin{margin:0 0 22px;background:#faf8f2;border-radius:16px;padding:10px}
.dfin img{border:0;background:transparent}
.dfin p{text-align:center;font-size:14px;color:#555;margin:6px 0 4px}
.dbtns.m{display:none}
@media(max-width:760px){.dview{grid-template-columns:1fr}.dbtns.m{display:flex;margin:0 0 18px}.dbtns.d,.dhint.d{display:none}}
</style>
"""

def dosan_pdf(x):
    return f"/dosan/{x['slug']}/omaju-3dpen-dosan-{x['slug']}.pdf"

def build_dosan():
    items = sorted(S.get("dosan", []), key=lambda x: x["no"], reverse=True)
    path = "/dosan/"
    ld = ldjson({"@context": "https://schema.org", "@graph": page_ld(path, "3D펜 무료 도안 — 오마주 HOMAGE", [
        {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": SITE + f"/dosan/{x['slug']}/", "name": f"3D펜 도안 {x['title']}"}
            for i, x in enumerate(items)]}])})
    out = head(path, "3D펜 도안 무료 다운로드 — 시즌·입체 도안 PDF | 오마주 HOMAGE",
               "오마주가 직접 그린 3D펜 도안을 A4 실제 크기 PDF로 무료로 나눠요. 크리스마스·겨울·입체 도안을 매주 새로 올려요.",
               None, ld + DOSAN_CSS)
    out += header(path)
    out += phead("FREE TEMPLATES", "3D펜 무료 도안",
                 "오마주가 직접 그린 도안을 A4 실제 크기 PDF로 나눠요. 집·교실에서 무료로 쓰세요.", "무료 도안")
    cards = "\n".join(f"""  <a class="dcard rv" href="/dosan/{x['slug']}/">
    <img src="/dosan/{x['slug']}/thumb.webp" alt="3D펜 도안 {esc(x['title'])}" loading="lazy" width="600" height="408">
    <div class="dm"><div class="dn">No.{x['no']} · {esc(x['season'])}</div><b>{esc(x['title'])}</b><span>{esc(x['sub'])} · {esc(x['level'])} · {esc(x['minutes'])}</span></div>
  </a>""" for x in items)
    out += f"""<section class="blk" style="padding-top:0"><div class="wrap">
<div class="dgrid">
{cards}
</div>
<p class="dnote">도안은 개인·가정·수업에서 무료로 쓸 수 있어요. 다른 곳에 다시 올리거나 판매하는 것은 안 돼요. 새 도안은 매주 올라와요.</p>
</div></section>
"""
    out += closing() + FOOTER + REVEAL + "</body>\n</html>\n"
    write("dosan/index.html", out)
    for x in items:
        p = f"/dosan/{x['slug']}/"
        pdf = dosan_pdf(x)
        img = pdf[:-4] + ".jpg"
        fin = f"<div class=\"dfin rv\"><img src=\"{p}finished.webp\" alt=\"3D펜 도안 {esc(x['title'])} 완성 모습\" width=\"1200\" height=\"1200\" loading=\"lazy\"><p>완성하면 이런 모습이에요 · <a href=\"{pdf[:-4]}-finished.jpg\" download>완성 이미지 저장</a></p></div>" if x.get("finished") else ""
        how = {"@type": "HowTo", "name": f"3D펜 도안 {x['title']} 만들기", "totalTime": "PT30M",
               "image": SITE + p + "preview.webp",
               "step": [{"@type": "HowToStep", "position": i + 1, "text": st} for i, st in enumerate(x["steps"])],
               "tool": [{"@type": "HowToTool", "name": "3D펜(PLA 1.75mm)"}]}
        ldp = ldjson({"@context": "https://schema.org", "@graph": page_ld(p, f"3D펜 도안 {x['title']} — 오마주 HOMAGE", [how])})
        out = head(p, f"3D펜 도안 {x['title']} — {x['sub']} 무료 PDF | 오마주 HOMAGE", x["desc"], None, ldp + DOSAN_CSS)
        out += header("/dosan/")
        out += phead(f"FREE TEMPLATE No.{x['no']}", f"3D펜 도안 · {esc(x['title'])}", esc(x["desc"]), "무료 도안")
        steps = "".join(f"<li>{esc(st)}</li>" for st in x["steps"])
        out += f"""<section class="blk" style="padding-top:0"><div class="wrap">
<div class="dview">
  <div>{fin}<div class="dbtns m"><a class="dbtn pdf" href="{pdf}" download data-dosan="{x['no']}" data-kind="pdf">⬇ 인쇄용 PDF 내려받기</a><a class="dbtn img" href="{img}" download data-dosan="{x['no']}" data-kind="img">🖼 이미지로 저장 (갤러리·공유용)</a><p class="dhint">아이폰에서 이미지가 새 창으로 열리면 그림을 길게 눌러 「사진에 저장」을 고르세요.</p></div><a href="{img}" class="rv"><img src="{p}preview.webp" alt="3D펜 도안 {esc(x['title'])} 미리보기" width="1000" height="1414"></a></div>
  <div class="rv">
    <ul class="dmeta">
      <li><b>난이도</b>{esc(x['level'])}</li><li><b>걸리는 시간</b>{esc(x['minutes'])}</li>
      <li><b>추천 색</b>{esc(x['colors'])}</li><li><b>종이</b>A4 · 배율 100%로 인쇄</li>
    </ul>
    <div class="dbtns d">
      <a class="dbtn pdf" href="{pdf}" download data-dosan="{x['no']}" data-kind="pdf">⬇ 인쇄용 PDF 내려받기</a>
      <a class="dbtn img" href="{img}" download data-dosan="{x['no']}" data-kind="img">🖼 이미지로 저장 (휴대폰 갤러리·공유용)</a>
    </div>
    <p class="dhint d">아이폰에서 이미지가 새 창으로 열리면 그림을 길게 눌러 「사진에 저장」을 고르세요.</p>
    <h3 style="margin-top:26px">이렇게 만들어요</h3>
    <ol class="dsteps">{steps}</ol>
    <p class="dwarn">노즐이 뜨거워요. 만 14세 미만은 보호자와 함께 사용하세요.</p>
    <p class="dnote">이 도안은 오마주 P67 3D펜과 PLA 1.75mm 필라멘트로 그렸어요. 투명지가 없으면 <a href="/guide/p67/">P67 안내 페이지</a>의 팁을 보세요.</p>
    <p class="dnote">개인·가정·수업 무료 사용 · 재배포·판매 금지 · © 오마주</p>
    <p style="margin-top:18px"><a class="btn" href="/products/">P67 3D펜 · PLA 24색 보기</a> <a href="/dosan/" style="margin-left:10px">다른 도안 보기 →</a></p>
  </div>
</div>
</div></section>
"""
        out += closing() + FOOTER + REVEAL + "</body>\n</html>\n"
        write(f"dosan/{x['slug']}/index.html", out)

# ── 링크 페이지 (인스타 프로필 링크) ─────────────────────────
# 시즌이 바뀌면 site.json season 만 고치면 색·무늬·문구가 함께 바뀐다.
# 무늬는 season.key 의 계절(winter/spring/summer/autumn) 또는 season.links_motif 로 고른다.
LINK_MOTIFS = {
    "winter": ("linear-gradient(180deg,#EEF4FF 0%,#FBF8F1 55%,#F3EEFF 100%)",
               "radial-gradient(circle,#ffffff 0 2.2px,transparent 3px),radial-gradient(circle,#D7E4FF 0 1.6px,transparent 2.4px)",
               "38px 38px, 23px 23px"),
    "spring": ("linear-gradient(180deg,#FFF1F4 0%,#FBF8F1 55%,#EEFBF1 100%)",
               "radial-gradient(ellipse 3px 2px,#FFC2D1 0 2.5px,transparent 3.5px),radial-gradient(circle,#D8F3DF 0 1.6px,transparent 2.4px)",
               "44px 40px, 27px 27px"),
    "summer": ("linear-gradient(180deg,#E8F8FF 0%,#FBF8F1 55%,#FFF6DB 100%)",
               "radial-gradient(circle,#BFEAFF 0 2px,transparent 3px),radial-gradient(circle,#FFE7A8 0 1.6px,transparent 2.4px)",
               "40px 40px, 25px 25px"),
    "autumn": ("linear-gradient(180deg,#FFF3E4 0%,#FBF8F1 55%,#F7EFE3 100%)",
               "radial-gradient(ellipse 3px 2px,#F7C28A 0 2.5px,transparent 3.5px),radial-gradient(circle,#EED9B8 0 1.6px,transparent 2.4px)",
               "42px 42px, 26px 26px"),
}

def build_links():
    se = S["season"]
    key = se.get("links_motif") or next((k for k in LINK_MOTIFS if k in se.get("key", "")), "winter")
    bg, motif, size = LINK_MOTIFS[key]
    a1, a2, a3 = (se.get("accent") or ["#9E7E40", "#FF8A7A", "#6CC3F5"])[:3]
    feat = ""
    if S.get("dosan"):
        x = S["dosan"][-1]   # 가장 최근 도안
        feat = (f'<a class="feat" href="/dosan/{x["slug"]}/">'
                f'<img src="/dosan/{x["slug"]}/finished.webp" width="1200" height="1200" alt="3D펜 무료 도안 {esc(x["title"])}">'
                f'<div class="fb"><div class="ft"><div class="fn">NEW · FREE TEMPLATE No.{x["no"]}</div>'
                f'<div class="fh">무료 도안 「{esc(x["title"])}」</div>'
                f'<div class="fs">{esc(x["level"])} · {esc(x["minutes"])} · A4 PDF</div></div>'
                f'<span class="go">무료 받기</span></div></a>\n'
                f'  <a class="more" href="/dosan/">무료 도안 전체 보기 ({len(S["dosan"])}개) →</a>')
    t = (ROOT / "_build/links/template.html").read_text(encoding="utf-8")
    for k, v in {"BG": bg, "MOTIF": motif + ";background-size:" + size, "A1": a1, "A2": a2, "A3": a3,
                 "SLABEL": esc(se.get("label", "")), "SHEAD": esc(se.get("headline", "")), "FEAT": feat}.items():
        t = t.replace("{{" + k + "}}", v)
    write("links/index.html", t)

if __name__ == "__main__":
    build_home(); build_products(); build_school(); build_support(); build_news(); build_dosan(); build_links(); build_sitemap()
