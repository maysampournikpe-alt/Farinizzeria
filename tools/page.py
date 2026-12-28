"""Prints index.html. Menu lives in MENU so a price or dish is a one-line edit.
Run: python3 tools/page.py > index.html
"""
import json
from html import escape as e

PRICE = None  # None shows a visible "Price to confirm" placeholder
# (style, name, description, artwork, price, alt)
MENU = [
 ('roman', 'Dolce Inferno', 'Crushed tomatoes, mozzarella, pepperoni, ricotta, basil and Rocoto hot honey.', 'roman-dolce', PRICE, 518),
 ('roman', 'Rocoto Chicken', 'Rotisserie chicken, Rocoto sauce, mozzarella, red onion, pepperoncini, cotija, house ranch and cilantro.', 'roman-rocoto', PRICE, 518),
 ('roman', 'Margherita', 'Crushed tomatoes, mozzarella, basil and extra virgin olive oil.', 'roman-margherita', PRICE, 518),
 ('roman', 'Veggie Supreme', 'Mushrooms, red bell pepper, red onion, black olives and cotija, finished with arugula and balsamic.', 'roman-veggie', PRICE, 518),
 ('roman', 'Pepperoni', 'Crushed tomatoes, mozzarella and a lot of pepperoni.', 'roman-pepperoni', PRICE, 518),
 ('roman', 'Cheese', 'Crushed tomatoes and mozzarella. For people who know.', 'roman-cheese', PRICE, 518),
 ('ny', 'Dolce Inferno', 'The same sweet heat, on a thin round pie.', 'ny-dolce', PRICE, 720),
 ('ny', 'Pepperoni', 'Crushed tomatoes, mozzarella and pepperoni.', 'ny-pepperoni', PRICE, 720),
 ('ny', 'Rocoto Chicken', 'Rotisserie chicken, Rocoto sauce, cotija and house ranch.', 'ny-rocoto', PRICE, 720),
 ('ny', 'Meat Lovers', 'Pepperoni, Italian sausage and ham.', 'ny-meat', PRICE, 720),
 ('focaccia', 'Prosciutto Primo', '20 month Prosciutto di Parma, fresh mozzarella, tomato, basil, vinaigrette and balsamic.', 'prosciutto', PRICE, 480),
 ('focaccia', 'Mortadella Club', 'Mortadella, burrata, pistachios, pistachio cream and vinaigrette.', 'mortadella', PRICE, 480),
 ('focaccia', 'Porquísima', 'Porchetta, mozzarella, arugula, sun dried tomatoes, dijonnaise and vinaigrette.', 'porchetta', PRICE, 480),
 ('focaccia', 'Pestoloco', 'Genovese basil pesto, tomato, fresh mozzarella, arugula and vinaigrette.', 'pesto', PRICE, 480),
 ('dolci', 'Tiramisu', 'Coffee, cream and cocoa.', 'tiramisu', PRICE, 480),
 ('dolci', 'Limoncello Cheesecake', 'Bright, creamy, lemony.', 'cheesecake', PRICE, 480),
 ('dolci', 'Chocolate Gelato', 'Regular or kid size.', 'gelato-chocolate', PRICE, 480),
 ('dolci', 'Vanilla Gelato', 'Good alone. Better next to tiramisu.', 'gelato-vanilla', PRICE, 480),
]
STYLES = {'roman': 'Roman pizza', 'ny': 'New York pizza', 'focaccia': 'Focaccia sandwiches', 'dolci': 'Desserts and gelato'}
ORDER, CATER = 'https://plumafarina.com/order', 'https://plumafarina.com/order-catering'
MAPS = 'https://www.google.com/maps/search/?api=1&amp;query=Farina+Pizzeria+1701+S+McColl+Rd+Ste+13+Edinburg+TX+78539'
EMBED = 'https://www.google.com/maps?q=1701+S+McColl+Rd+Ste+13,+Edinburg,+TX+78539&amp;z=15&amp;output=embed'

def card(i, m):
    k, name, desc, art, price, h = m
    w = 705 if k == 'focaccia' else 600 if k == 'dolci' else 720
    d = e(desc) if desc else '<span class="todo">Ingredients to confirm</span>'
    p = e(price) if price else '<span class="todo">Price to confirm</span>'
    return f'''        <li class="dish {k}" data-style="{k}">
          <div class="plate"><img src="assets/art/{art}.webp" width="{w}" height="{h}" loading="lazy" decoding="async" alt="Illustration of {e(name)}, {STYLES[k].lower()}"><span class="slot">Photo slot {i}</span></div>
          <h3>{e(name)}</h3>
          <p class="kind">{STYLES[k]}</p>
          <p>{d}</p>
          <p class="price">{p}</p>
        </li>'''

LD = {'@context': 'https://schema.org', '@type': 'Restaurant', 'name': 'Farina Pizzeria', 'slogan': "Crust me, you'll love it.",
 'servesCuisine': ['Pizza', 'Roman pizza', 'New York pizza', 'Italian'], 'telephone': '+1-956-450-8521', 'url': 'https://plumafarina.com/farina',
 'address': {'@type': 'PostalAddress', 'streetAddress': '1701 S McColl Rd, Ste 13', 'addressLocality': 'Edinburg', 'addressRegion': 'TX', 'postalCode': '78539', 'addressCountry': 'US'},
 'openingHoursSpecification': [
  {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'], 'opens': '11:00', 'closes': '21:30'},
  {'@type': 'OpeningHoursSpecification', 'dayOfWeek': 'Sunday', 'opens': '11:00', 'closes': '20:30'}],
 'sameAs': ['https://facebook.com/farinapizzeria', 'https://instagram.com/farinapizza.usa', 'https://tiktok.com/@farinapizza.usa'],
 'potentialAction': {'@type': 'OrderAction', 'target': ORDER},
 'hasMenu': {'@type': 'Menu', 'hasMenuSection': [{'@type': 'MenuSection', 'name': n, 'hasMenuItem': [
    {'@type': 'MenuItem', 'name': m[1], **({'description': m[2]} if m[2] else {})} for m in MENU if m[0] == k]} for k, n in STYLES.items()]}}

STOPS = [(0, 'Flour meets water', 'Flour, water, yeast and salt. Nothing in the bowl looks like dinner yet.'),
 (12, 'The yeast wakes up', 'It feeds on the flour and lets out gas. The first small bubbles show.'),
 (24, 'Halfway, and no shortcuts', 'Slow fermentation is where the flavor comes from. So the dough waits.'),
 (36, 'The dough relaxes', 'It turns soft and stretchy, full of air that will puff up in the heat.'),
 (48, 'Ready for the oven', 'Two full days for one crust. You will taste the difference in the first bite.')]

FILTERS = [('all', 'Everything')] + [('roman', 'Roman'), ('ny', 'New York'), ('focaccia', 'Focaccia'), ('dolci', 'Desserts')]
cnt = lambda k: len(MENU) if k == 'all' else sum(m[0] == k for m in MENU)
nl = '\n'
print(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Farina Pizzeria in Edinburg, TX | Roman and New York Pizza</title>
<meta name="description" content="Roman and New York pizza, focaccia sandwiches and gelato in Edinburg, Texas, on dough fermented for 48 hours. 1701 S McColl Rd, Ste 13. Call 956 450 8521.">
<!-- Concept only: keeps this copy out of Google. Remove this line when the site goes live. -->
<meta name="robots" content="noindex">
<meta name="theme-color" content="#b91d47">
<meta property="og:type" content="website">
<meta property="og:title" content="Farina Pizzeria, Edinburg TX">
<meta property="og:description" content="Crust me, you'll love it. Roman and New York pizza on 48 hour dough.">
<meta property="og:image" content="https://farinizzeria-app-7a27.vercel.app/assets/share.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/anybody-latin-wdth-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="styles.css">
<script>if(!matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('motion')</script>
<script src="main.js" defer></script>
<script type="application/ld+json">{json.dumps(LD, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#menu">Skip to the menu</a>
<header class="top">
  <a class="logo" href="#home" aria-label="Farina Pizzeria, back to top">Farina</a>
  <nav aria-label="Main">
    <a href="#dough">Our dough</a><a href="#menu">Menu</a><a href="#styles">Roman vs New York</a><a href="#catering">Catering</a><a href="#visit">Visit us</a>
  </nav>
  <a class="status" href="#visit" data-status><span>See hours</span></a>
  <a class="btn order-top" href="{ORDER}">Order Now</a>
</header>

<main>
<section class="hero" id="home" aria-label="Welcome">
  <div class="stage">
    <canvas aria-hidden="true"></canvas>
    <img class="hero-still" src="assets/art/ny-dolce.webp" width="720" height="720" alt="Illustration of the Dolce Inferno, a round pizza with pepperoni, ricotta, basil and hot honey" loading="lazy">
    <h1><span>Crust me,</span> <span>you’ll love it.</span></h1>
    <div class="intro">
      <p>Roman and New York pizza in Edinburg, Texas, on dough we ferment for 48 hours.</p>
      <p class="hint">Scroll to build a pizza</p>
    </div>
    <div class="recipe">
      <h2>Dolce Inferno</h2>
      <ol>
        <li>Crushed tomatoes</li><li>Mozzarella</li><li>Pepperoni</li><li>Ricotta</li><li>Basil</li><li>Rocoto hot honey</li>
      </ol>
      <a class="btn cream" href="{ORDER}">Order this pizza</a>
    </div>
  </div>
</section>

<section class="dough" id="dough" aria-labelledby="dough-h">
  <div class="tub">
    <div class="layer">
      <h2 id="dough-h">Our dough takes two days off</h2>
      <p class="clock" aria-hidden="true"><b>0</b><span>hours</span></p>
      <ol class="stops">
{nl.join(f'        <li data-h="{h}"><strong><span class="hr">Hour {h}. </span>{t}</strong><p>{d}</p></li>' for h, t, d in STOPS)}
      </ol>
      <div class="marks" aria-hidden="true">{''.join(f'<i style="--h:{h}">{h} h</i>' for h in (12, 24, 36, 48))}</div>
    </div>
  </div>
</section>

<section class="menu" id="menu" aria-labelledby="menu-h">
  <div class="menu-head">
    <h2 id="menu-h">What are you hungry for?</h2>
    <div class="filters" role="group" aria-label="Filter the menu">
{nl.join(f'      <button type="button" data-filter="{k}" aria-pressed="{str(k == "all").lower()}">{n} <small>{cnt(k)}</small></button>' for k, n in FILTERS)}
    </div>
    <p class="sr" role="status" data-count></p>
  </div>
  <ul class="dishes">
{nl.join(card(i + 1, m) for i, m in enumerate(MENU))}
  </ul>
  <p class="menu-foot"><a class="btn" href="{ORDER}">See the full menu and order</a></p>
</section>

<section class="versus" id="styles" aria-labelledby="vs-h">
  <h2 id="vs-h" class="sr">Roman vs New York pizza</h2>
  <div class="side roman">
    <img src="assets/art/roman-dolce.webp" width="720" height="518" loading="lazy" alt="Illustration of a rectangular Roman pizza">
    <h3>Roman</h3>
    <dl>
      <div><dt>Shape</dt><dd>A long rectangle</dd></div>
      <div><dt>Crust</dt><dd>Thicker and full of air</dd></div>
      <div><dt>Bite</dt><dd>Crisp under, soft inside</dd></div>
      <div><dt>How to eat it</dt><dd>Pick it up. It holds.</dd></div>
    </dl>
    <a class="btn cream" href="#menu" data-go="roman">See Roman pizzas</a>
  </div>
  <p class="vs" aria-hidden="true">or</p>
  <div class="side ny">
    <img src="assets/art/ny-pepperoni.webp" width="720" height="720" loading="lazy" alt="Illustration of a round New York pepperoni pizza">
    <h3>New York</h3>
    <dl>
      <div><dt>Shape</dt><dd>A big round pie</dd></div>
      <div><dt>Crust</dt><dd>Thin with a puffy edge</dd></div>
      <div><dt>Bite</dt><dd>Chewy and bendy</dd></div>
      <div><dt>How to eat it</dt><dd>Fold it. Lean forward.</dd></div>
    </dl>
    <a class="btn cream" href="#menu" data-go="ny">See New York pizzas</a>
  </div>
</section>

<section class="catering" id="catering" aria-labelledby="cat-h">
  <div class="belt" aria-hidden="true"><div>{''.join(f'<img src="assets/art/{a}.webp" width="720" height="518" loading="lazy" alt="">' for a in ('roman-dolce', 'roman-rocoto', 'roman-cheese') * 2)}</div></div>
  <div class="cat-body">
    <h2 id="cat-h">Feed the whole room</h2>
    <div>
      <p>Office lunches, birthdays, holiday get togethers. Tell us how many people are coming and we will take care of the pizza.</p>
      <a class="btn cream" href="{CATER}">Order catering</a>
      <a class="plain" href="tel:+19564508521">Or call 956 450 8521</a>
    </div>
    <div class="empty-slot"><b>Photo slot 19</b><span>A real catering spread, shot from the side in daylight. 1600 x 1200.</span></div>
  </div>
</section>

<section class="visit" id="visit" aria-labelledby="visit-h">
  <div class="visit-info">
    <h2 id="visit-h">Come hungry</h2>
    <p class="status big" data-status><span>See hours below</span></p>
    <address>
      <a href="{MAPS}">1701 S McColl Rd, Ste 13<br>Edinburg, TX 78539</a>
    </address>
    <p>We share the space with Pluma Rotisserie Chicken, so everyone at the table gets what they want.</p>
    <table>
      <caption class="sr">Opening hours, Central Time</caption>
      <tr data-days="1-6"><th scope="row">Monday to Saturday</th><td>11 AM to 9:30 PM</td></tr>
      <tr data-days="0"><th scope="row">Sunday</th><td>11 AM to 8:30 PM</td></tr>
    </table>
    <div class="acts"><a class="btn" href="tel:+19564508521">Call 956 450 8521</a><a class="btn line" href="{MAPS}">Get directions</a></div>
  </div>
  <div class="map">
    <p>Map loading. <a href="{MAPS}">Open it in Google Maps</a></p>
    <iframe title="Map to Farina Pizzeria, 1701 S McColl Rd, Edinburg" src="{EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
  </div>
</section>
</main>

<footer>
  <p class="bye" aria-hidden="true">Farina</p>
  <div class="foot">
    <p>Farina Pizzeria<br>1701 S McColl Rd, Ste 13<br>Edinburg, TX 78539<br><a href="tel:+19564508521">956 450 8521</a></p>
    <ul>
      <li><a href="{ORDER}">Order online</a></li><li><a href="{CATER}">Catering</a></li><li><a href="#menu">Menu</a></li><li><a href="#visit">Hours and map</a></li>
    </ul>
    <ul>
      <li><a href="https://facebook.com/farinapizzeria">Facebook</a></li><li><a href="https://instagram.com/farinapizza.usa">Instagram</a></li><li><a href="https://tiktok.com/@farinapizza.usa">TikTok</a></li>
    </ul>
    <p class="note">Design concept, not the official website.</p>
  </div>
</footer>
<nav class="dock" aria-label="Order or call"><a class="btn" href="{ORDER}">Order Now</a><a class="btn line" href="tel:+19564508521" aria-label="Call 956 450 8521">Call</a></nav>
</body>
</html>''')
