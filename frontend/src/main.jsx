import React, { useEffect, useMemo, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'
import { buildGroups, CollectionCards, CollectionBrowser } from './Collections'

const currentRoute = () => window.location.hash.startsWith('#/') ? window.location.hash.slice(1) : ''
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '')
const apiUrl = path => `${API_BASE_URL}${path}`
const mediaUrl = path => !path || /^(https?:)?\/\//i.test(path) || path.startsWith('data:') ? path : `${API_BASE_URL}${path.startsWith('/') ? path : `/${path}`}`
const staticAsset = path => `${import.meta.env.BASE_URL}${path.replace(/^\//, '')}`
const money = value => new Intl.NumberFormat('fr-TN', { style: 'currency', currency: 'TND', currencyDisplay: 'code', minimumFractionDigits: 3, maximumFractionDigits: 3 }).format(Number(value))
const read = key => { try { return JSON.parse(localStorage.getItem(key)) || {} } catch { return {} } }

function Icon({ name, size = 23, filled = false }) {
  const paths = {
    search: <><circle cx="10.5" cy="10.5" r="6.8"/><path d="m16 16 5 5"/></>,
    heart: <path d="M20.8 8.7c0 4.4-8.8 10.7-8.8 10.7S3.2 13.1 3.2 8.7a4.7 4.7 0 0 1 8.8-2.3 4.7 4.7 0 0 1 8.8 2.3Z"/>,
    bag: <><path d="M5 8h14l1.2 13H3.8L5 8Z"/><path d="M8.5 9V6a3.5 3.5 0 0 1 7 0v3"/></>,
    arrow: <><path d="M3 12h17m-6-6 6 6-6 6"/></>,
    close: <path d="m5 5 14 14M19 5 5 19"/>,
    bell: <><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/><path d="M10 21h4"/></>,
    menu: <path d="M3 7h18M3 12h18M3 17h18"/>,
    sparkle: <path d="M12 2c.8 5.3 3.7 8.2 10 10-6.3 1.8-9.2 4.7-10 10-.8-5.3-3.7-8.2-10-10C8.3 10.2 11.2 7.3 12 2Z"/>
  }
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill={filled ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="1.55" strokeLinecap="round" strokeLinejoin="round">{paths[name]}</svg>
}

function App() {
  const [route, setRoute] = useState(currentRoute)
  const [products, setProducts] = useState([])
  const [catalogCategories, setCatalogCategories] = useState([])
  const [groupImages, setGroupImages] = useState({})
  const [deliveryFee, setDeliveryFee] = useState(0)
  const [status, setStatus] = useState('loading')
  const [filter, setFilter] = useState('Tout')
  const [favorites, setFavorites] = useState(() => read('dream-favorites'))
  const [cart, setCart] = useState(() => read('dream-cart'))
  const [panel, setPanel] = useState(null)
  const [selected, setSelected] = useState(null)
  const [selectedImage, setSelectedImage] = useState('')
  const [imageZoom, setImageZoom] = useState(false)
  const [selectedColor, setSelectedColor] = useState('')
  const [selectedSize, setSelectedSize] = useState('')
  const [query, setQuery] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [order, setOrder] = useState(null)
  const load = () => {
    setStatus('loading')
    fetch(apiUrl('/api/products/')).then(r => { if (!r.ok) throw Error(); return r.json() })
      .then(d => {
        setProducts(d.products.map(p => ({ ...p, image: mediaUrl(p.image), images: (p.images || []).map(image => ({ ...image, url: mediaUrl(image.url) })) })))
        setCatalogCategories(d.categories.map(category => ({ ...category, image: mediaUrl(category.image) })))
        setGroupImages(Object.fromEntries(Object.entries(d.group_images || {}).map(([key, value]) => [key, mediaUrl(value)])))
        setDeliveryFee(Number(d.delivery_fee || 0)); setStatus('ready')
      }).catch(() => setStatus('error'))
  }
  useEffect(load, [])
  useEffect(() => {
    const onHashChange = () => setRoute(currentRoute())
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])
  useEffect(() => {
    if (route) window.scrollTo(0, 0)
    else if (window.location.hash) requestAnimationFrame(() => document.getElementById(window.location.hash.slice(1))?.scrollIntoView())
  }, [route])
  useEffect(() => { localStorage.setItem('dream-favorites', JSON.stringify(favorites)) }, [favorites])
  useEffect(() => { localStorage.setItem('dream-cart', JSON.stringify(cart)) }, [cart])
  useEffect(() => {
    if (!panel) return
    const close = e => { if (e.key === 'Escape') imageZoom ? setImageZoom(false) : setPanel(null) }
    document.addEventListener('keydown', close)
    document.body.style.overflow = 'hidden'
    return () => { document.removeEventListener('keydown', close); document.body.style.overflow = '' }
  }, [panel, imageZoom])
  useEffect(() => { if (notice) { const t = setTimeout(() => setNotice(''), 2800); return () => clearTimeout(t) } }, [notice])
  const toggleFavorite = id => setFavorites(prev => ({ ...prev, [id]: !prev[id] }))
  const changeQty = (id, delta) => setCart(prev => {
    const next = { ...prev }; const n = Math.min(20, (next[id] || 0) + delta)
    if (n <= 0) delete next[id]; else next[id] = n
    return next
  })
  const groups = useMemo(() => buildGroups(catalogCategories, products, groupImages), [catalogCategories, products, groupImages])
  const categories = ['Tout', ...catalogCategories.map(c => c.name)]
  const cartItems = Object.entries(cart).map(([key, quantity]) => {
    const [idText, colorText, sizeText] = key.split('::')
    const p = products.find(item => item.id === Number(idText))
    if (!p || quantity < 1) return null
    return { ...p, cartKey: key, quantity,
      selectedColor: colorText === undefined ? (p.colors?.[0]?.name || p.color || '') : decodeURIComponent(colorText),
      selectedSize: sizeText === undefined ? (p.sizes?.find(size => size.available)?.name || '') : decodeURIComponent(sizeText) }
  }).filter(Boolean)
  const count = cartItems.reduce((n, p) => n + p.quantity, 0)
  const subtotal = cartItems.reduce((n, p) => n + Number(p.price) * p.quantity, 0)
  const total = subtotal + deliveryFee
  const visible = products.filter(p => filter === 'Tout' || p.category === filter)
  const searchResults = useMemo(() => products.filter(p => (p.name + ' ' + p.category + ' ' + p.color).toLowerCase().includes(query.toLowerCase().trim())), [products, query])
  const imagesForColor = (p, color) => {
    const matching = (p.images || []).filter(image => image.url && image.color === color)
    if (matching.length) return matching
    const common = (p.images || []).filter(image => image.url && !image.color)
    if (common.length) return common
    return p.image ? [{ id: 'cover', url: p.image, color: '' }] : (p.images || []).filter(image => image.url)
  }
  const galleryImages = selected ? imagesForColor(selected, selectedColor) : []
  const moveGallery = delta => {
    if (galleryImages.length < 2) return
    const current = galleryImages.findIndex(image => image.url === selectedImage)
    const next = (Math.max(current, 0) + delta + galleryImages.length) % galleryImages.length
    setSelectedImage(galleryImages[next].url)
  }
  useEffect(() => {
    if (panel !== 'product' || !selected || galleryImages.length < 2) return
    const timer = window.setInterval(() => {
      setSelectedImage(current => {
        const index = galleryImages.findIndex(image => image.url === current)
        return galleryImages[(Math.max(index, 0) + 1) % galleryImages.length].url
      })
    }, 8000)
    return () => window.clearInterval(timer)
  }, [panel, selected, selectedColor, selectedImage])
  useEffect(() => {
    if (panel !== 'product' || !imageZoom || galleryImages.length < 2) return
    const navigate = event => {
      if (event.key === 'ArrowRight') moveGallery(1)
      if (event.key === 'ArrowLeft') moveGallery(-1)
    }
    document.addEventListener('keydown', navigate)
    return () => document.removeEventListener('keydown', navigate)
  }, [panel, imageZoom, selectedColor, selectedImage])
  const openProduct = p => {
    setImageZoom(false)
    setSelected(p)
    setSelectedColor(p.colors?.[0]?.name || p.color || '')
    setSelectedSize(p.sizes?.find(size => size.available)?.name || '')
    setSelectedImage(imagesForColor(p, p.colors?.[0]?.name || p.color || '')[0]?.url || '')
    setPanel('product')
  }
  const selectProductColor = color => {
    setSelectedColor(color.name)
    const images = imagesForColor(selected, color.name)
    setSelectedImage(images[0]?.url || '')
  }
  const add = (p, checkout = false) => {
    const key = [p.id, encodeURIComponent(selectedColor || p.colors?.[0]?.name || p.color || ''),
      encodeURIComponent(selectedSize || p.sizes?.find(size => size.available)?.name || '')].join('::')
    changeQty(key, 1)
    setNotice(checkout ? '' : p.name + ' ajouté au panier')
    setPanel(checkout ? 'checkout' : 'cart')
  }
  const orderProduct = p => openProduct(p)
  const submitOrder = async e => {
    e.preventDefault(); setBusy(true); setNotice('')
    const form = new FormData(e.currentTarget)
    try {
      const r = await fetch(apiUrl('/api/orders/'), { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Storefront-Request': 'dream-story-v1' },
        body: JSON.stringify({ name: form.get('name'), email: form.get('email'), phone: form.get('phone'), address: form.get('address'),
          items: cartItems.map(p => ({ id: p.id, quantity: p.quantity, color: p.selectedColor, size: p.selectedSize })) }) })
      if (!r.ok) throw Error()
      const data = await r.json(); setOrder(data); setCart({}); setPanel('success')
    } catch { setNotice('Commande impossible. Vérifiez les informations et réessayez.') }
    finally { setBusy(false) }
  }
  const title = { search: 'Rechercher', favorites: 'Mes favoris', cart: 'Mon panier', product: 'Détail du produit', checkout: 'Finaliser la commande', success: 'Commande enregistrée', menu: 'Menu' }
  const miniList = list => list.length ? <div className="mini-list">{list.map(p => <button className="mini-item" key={p.id} onClick={() => openProduct(p)}>
    {p.image && <img src={p.image} alt=""/>}<span><strong>{p.name}</strong><small>{p.color} · {money(p.price)}</small></span><Icon name="arrow" size={18}/>
  </button>)}</div> : <p className="empty">Aucun produit pour le moment.</p>
  const renderProduct = p => <article className="product-card" key={p.id}>
            <div className="product-photo"><button className="photo-link" onClick={() => openProduct(p)} aria-label={'Voir ' + p.name}>{p.image ? <img src={p.image} alt={p.name}/> : <span className="image-placeholder">Photo à venir</span>}</button>
              <button className={'favorite ' + (favorites[p.id] ? 'chosen' : '')} aria-label={'Favori : ' + p.name} aria-pressed={!!favorites[p.id]} onClick={() => toggleFavorite(p.id)}><Icon name="heart" size={23} filled={!!favorites[p.id]}/></button>
            </div>
            <div className="product-info"><button onClick={() => openProduct(p)}>{p.name}</button><strong>{money(p.price)}</strong></div><p>{p.color}</p>
            <div className="product-buttons">
              <button className="primary order-button" onClick={() => orderProduct(p)}>Choisir options <Icon name="arrow" size={17}/></button>
              <button className="details-link" onClick={() => openProduct(p)}>Voir le produit</button>
            </div>
          </article>
  return <>
    <div className="announcement"><Icon name="sparkle" size={17}/> Découvrez la nouvelle collection&nbsp; — &nbsp;Fakhama</div>
    <header id="haut" className="header">
      <a className="brand" href="#haut"><img src={staticAsset('images/logo.webp')} alt=""/><span>Dream Story<small>BY YOSRA</small></span></a>
      <nav className="desktop-nav" aria-label="Navigation principale">
        {Object.values(groups).map(g => <a key={g.slug} href={'#/collections/' + g.slug}>{g.label}</a>)}<a href="#/collections">Collections</a><a href="#histoire">Notre histoire</a>
      </nav>
      <div className="actions">
        <button aria-label="Rechercher" onClick={() => { setQuery(''); setPanel('search') }}><Icon name="search"/></button>
        <button aria-label="Mes favoris" onClick={() => setPanel('favorites')}><Icon name="heart"/></button>
        <button className="bag" aria-label={'Panier, ' + count + ' articles'} onClick={() => setPanel('cart')}><Icon name="bag"/><b>{count}</b></button>
        <button className="mobile-menu" aria-label="Ouvrir le menu" onClick={() => setPanel('menu')}><Icon name="menu"/></button>
      </div>
    </header>
    <main>
      {route ? <CollectionBrowser route={route} groups={groups} products={products} status={status} reload={load} renderProduct={renderProduct} Arrow={Icon}/> : <>
      <section className="hero">
        <div className="hero-copy">
          <div className="hero-inner">
            <div className="eyebrow left">Nouvelle collection</div>
            <h1>L’élégance<br/><em>en douceur.</em></h1>
            <p>Des abayas, robes et hijabs aux coupes fluides et aux teintes délicates, pensés pour vous accompagner au quotidien.</p>
            <a className="primary" href="#collections">Découvrir la collection <Icon name="arrow" size={20}/></a>
          </div>
        </div>
        <div className="hero-image"><img src={staticAsset('images/hero-fakhama.webp')} alt="Tenue bordeaux et hijab assorti dans un patio aux arches de pierre"/><span className="hero-tag"><Icon name="sparkle" size={17}/> Fakhama</span></div>
      </section>
      <section className="section collections" id="collections">
        <div className="section-heading"><div className="eyebrow">Le vestiaire Dream Story</div><h2>Nos collections</h2></div>
        <div className="home-collection-cards wrap">
          {Object.keys(groups).length ? <CollectionCards entries={Object.values(groups)} Arrow={Icon}/> : <p>Aucune collection pour le moment.</p>}
        </div>
      </section>
      <section className="section arrivals" id="nouveautes">
        <div className="section-heading"><div className="eyebrow">Sélection Dream Story</div><h2>Les nouveautés</h2></div>
        <div className="filters" aria-label="Filtrer les produits">{categories.map(cat => <button key={cat} className={filter === cat ? 'active' : ''} aria-pressed={filter === cat} onClick={() => setFilter(cat)}>{cat}</button>)}</div>
        <div className="product-grid wrap">
          {status === 'loading' && <p>Chargement du catalogue…</p>}
          {status === 'error' && <p>Le catalogue est indisponible. <button onClick={load}>Réessayer</button></p>}
          {status === 'ready' && visible.length === 0 && <p>Aucun produit dans cette collection.</p>}
          {visible.map(renderProduct)}
        </div>
      </section>
      <section className="story" id="histoire"><img src={staticAsset('images/logo.webp')} alt="Logo Dream Story by Yosra"/><div><div className="eyebrow plain">Notre histoire</div><h2>Dream Story by Yosra</h2><p>Un vestiaire de mode pudique, imaginé autour de coupes fluides, de couleurs douces et de pièces faciles à porter ensemble.</p><div className="story-social"><span>Suivez notre histoire</span><div className="social-links"><a href="https://www.facebook.com/profile.php?id=61595496092493" target="_blank" rel="noopener noreferrer" aria-label="Dream Story sur Facebook" title="Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 21v-8.2h2.8l.4-3.2h-3.2v-2c0-.9.3-1.6 1.6-1.6h1.7V3.1c-.8-.1-1.6-.2-2.4-.2-2.4 0-4.1 1.5-4.1 4.3v2.4H7.6v3.2h2.7V21z"/></svg></a><a href="https://www.instagram.com/dreamstorybyyosra" target="_blank" rel="noopener noreferrer" aria-label="Dream Story sur Instagram" title="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle className="social-dot" cx="17.7" cy="6.5" r="1"/></svg></a><a href="https://www.tiktok.com/@dreamstory2026?_r=1&_t=ZS-9CWZruwJMaf" target="_blank" rel="noopener noreferrer" aria-label="Dream Story sur TikTok" title="TikTok"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.5 3h3.1c.2 1.8 1.2 3.2 3.1 3.8v3.3a9.1 9.1 0 0 1-5-1.6v6.8a6.4 6.4 0 1 1-6.4-6.4c.5 0 1 0 1.5.2v3.5a2.9 2.9 0 1 0 1.7 2.7z"/></svg></a></div></div></div></section>
      </>}
    </main>
    <footer><strong>Dream Story by Yosra</strong><a href="#haut">Retour en haut</a><span>Mode pudique · Boutique en ligne</span></footer>
    {panel && <div className={'overlay ' + (panel === 'product' ? 'product-overlay' : '')} onMouseDown={e => { if (e.target === e.currentTarget) setPanel(null) }}>
      <aside className={'drawer ' + (panel === 'product' ? 'product-fullscreen' : '')} role="dialog" aria-modal="true" aria-label={title[panel]}>
        <div className="drawer-head"><h2>{title[panel]}</h2><button aria-label="Fermer" onClick={() => setPanel(null)} autoFocus><Icon name="close"/></button></div>
        {panel === 'search' && <><input className="field" placeholder="Rechercher un produit…" value={query} onChange={e => setQuery(e.target.value)}/>{miniList(searchResults)}</>}
        {panel === 'favorites' && miniList(products.filter(p => favorites[p.id]))}
        {panel === 'menu' && <div className="menu-list">{Object.values(groups).map(g => <a key={g.slug} href={'#/collections/' + g.slug} onClick={() => setPanel(null)}>{g.label}</a>)}<a href="#/collections" onClick={() => setPanel(null)}>Collections</a><a href="#histoire" onClick={() => setPanel(null)}>Notre histoire</a></div>}
        {panel === 'product' && selected && <div className="product-modal-layout">
          <div className="product-gallery">
            <button type="button" className="product-main-image" onClick={() => selectedImage && setImageZoom(true)} aria-label="Agrandir la photo du produit">{selectedImage ? <img src={selectedImage} alt={selected.name + (selectedColor ? ' — ' + selectedColor : '')}/> : <span className="image-placeholder">Photo à venir</span>}</button>
            {galleryImages.length > 1 && <>
              <button type="button" className="gallery-arrow previous" onClick={() => moveGallery(-1)} aria-label="Image précédente">‹</button>
              <button type="button" className="gallery-arrow next" onClick={() => moveGallery(1)} aria-label="Image suivante">›</button>
              <div className="product-thumbnails">
                {galleryImages.map((image, index) => <button type="button" key={image.id || image.url} className={selectedImage === image.url ? 'active' : ''} onClick={() => setSelectedImage(image.url)} aria-label={'Voir la photo ' + (index + 1)}><img src={image.url} alt=""/></button>)}
              </div>
            </>}
          </div>
          <div className="product-modal-info"><h3>{selected.name}</h3><p className="product-modal-price">{money(selected.price)}</p><p>{selected.description}</p>
            <div className="variant-fields">
              <div className="variant-block">
                <div className="variant-heading">Couleurs : <strong>{selectedColor || 'Non renseignées'}</strong></div>
                {selected.colors?.length > 0 && <div className="color-swatches" role="radiogroup" aria-label="Couleurs disponibles">
                  {selected.colors.map(color => <button type="button" key={color.name}
                    className={'color-swatch ' + (selectedColor === color.name ? 'chosen' : '')}
                    style={{ '--swatch-color': color.swatch || '#b7a69b' }} aria-label={'Couleur : ' + color.name}
                    aria-pressed={selectedColor === color.name} title={color.name}
                    onClick={() => selectProductColor(color)}><span/></button>)}
                </div>}
              </div>
              <div className="variant-block">
                <div className="variant-heading">Sélectionner une taille</div>
                {selected.sizes?.length ? <div className="size-options">{selected.sizes.map(size => size.available
                  ? <button type="button" key={size.name} className={'size-option ' + (selectedSize === size.name ? 'chosen' : '')}
                      aria-pressed={selectedSize === size.name} onClick={() => setSelectedSize(size.name)}>{size.name}</button>
                  : <div className="size-unavailable" key={size.name}><button type="button" className="size-option unavailable" disabled aria-label={size.name + ' indisponible'}><s>{size.name}</s></button><Icon name="bell" size={15}/></div>)}</div>
                  : <span className="muted">Tailles non renseignées</span>}
              </div>
            </div>
            <button className="primary full" onClick={() => add(selected, true)}>Passer une commande <Icon name="arrow" size={20}/></button>
            <button className="secondary full" onClick={() => add(selected)}>Ajouter au panier <Icon name="bag" size={20}/></button><button className="secondary full" onClick={() => toggleFavorite(selected.id)}>{favorites[selected.id] ? 'Retirer des favoris' : 'Ajouter aux favoris'}</button>
          </div>
        </div>}
        {panel === 'product' && imageZoom && selected && selectedImage && <div className="image-zoom" role="dialog" aria-modal="true" aria-label={'Photo agrandie : ' + selected.name} onClick={e => { if (e.target === e.currentTarget) setImageZoom(false) }}>
          <button type="button" className="zoom-close" onClick={() => setImageZoom(false)} aria-label="Fermer la photo agrandie"><Icon name="close" size={25}/></button>
          {galleryImages.length > 1 && <button type="button" className="zoom-arrow previous" onClick={() => moveGallery(-1)} aria-label="Image précédente">‹</button>}
          <img src={selectedImage} alt={selected.name + (selectedColor ? ' — ' + selectedColor : '')}/>
          {galleryImages.length > 1 && <button type="button" className="zoom-arrow next" onClick={() => moveGallery(1)} aria-label="Image suivante">›</button>}
          {galleryImages.length > 1 && <span className="zoom-count">{galleryImages.findIndex(image => image.url === selectedImage) + 1} / {galleryImages.length}</span>}
        </div>}
        {panel === 'cart' && <>{cartItems.length ? <><div className="mini-list">{cartItems.map(p => <div className="cart-row" key={p.cartKey}>{p.image && <img src={p.image} alt=""/>}<div><strong>{p.name}</strong><small>{[p.selectedColor, p.selectedSize].filter(Boolean).join(' · ') || 'Option standard'} · {money(p.price)}</small><div className="quantity"><button onClick={() => changeQty(p.cartKey, -1)} aria-label="Retirer une unité">−</button>{p.quantity}<button onClick={() => changeQty(p.cartKey, 1)} aria-label="Ajouter une unité">+</button></div></div></div>)}</div><div className="cart-totals"><p><span>Sous-total produits</span><strong>{money(subtotal)}</strong></p><p><span>Livraison</span><strong>{deliveryFee === 0 ? 'Gratuite' : money(deliveryFee)}</strong></p><p className="grand-total"><span>Total</span><strong>{money(total)}</strong></p></div><button className="primary full" onClick={() => setPanel('checkout')}>Passer une commande <Icon name="arrow" size={20}/></button></> : <p className="empty">Votre panier est vide.</p>}</>}
        {panel === 'checkout' && <form onSubmit={submitOrder} className="checkout">
          <div className="checkout-summary">
            <strong>Votre commande</strong>
            {cartItems.map(p => <div key={p.cartKey}><span>{p.name} · {[p.selectedColor, p.selectedSize].filter(Boolean).join(' / ') || 'Option standard'} × {p.quantity}</span><span>{money(Number(p.price) * p.quantity)}</span></div>)}
            <div><span>Sous-total produits</span><span>{money(subtotal)}</span></div>
            <div><span>Livraison</span><span>{deliveryFee === 0 ? 'Gratuite' : money(deliveryFee)}</span></div>
            <div className="summary-total"><strong>Total</strong><strong>{money(total)}</strong></div>
            <button type="button" className="details-link" onClick={() => setPanel('cart')}>Modifier le panier</button>
          </div>
          <label>Nom complet<input className="field" name="name" required maxLength={120}/></label>
          <label>Adresse e-mail<input className="field" type="email" name="email" required/></label>
          <label>Téléphone<input className="field" type="tel" name="phone" autoComplete="tel" inputMode="tel" placeholder="+216 12 345 678" pattern="[+0-9(). -]{7,30}" title="Saisissez un numéro de téléphone valide." required maxLength={30}/></label>
          <label>Adresse de livraison<textarea className="field" name="address" required maxLength={2000}/></label>
          <p className="muted">Aucun paiement en ligne n’est effectué.</p><button className="primary full" disabled={busy}>{busy ? 'Enregistrement…' : 'Enregistrer la commande'}</button></form>}
        {panel === 'success' && <><p>Votre commande n° {order?.id} a été enregistrée pour {money(order?.total)}.</p><button className="primary full" onClick={() => setPanel(null)}>Continuer la visite</button></>}
      </aside>
    </div>}
    {notice && <div className="toast" role="status">{notice}</div>}
  </>
}

createRoot(document.getElementById('root')).render(<App/>)

