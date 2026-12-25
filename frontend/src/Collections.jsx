import React from 'react'

export function buildGroups(categories, products, groupImages = {}) {
  const groups = {}
  for (const category of categories) {
    const group = groups[category.group] ||= { slug: category.group, label: category.group_label, categories: [] }
    const image = category.image || products.find(p => p.category_slug === category.slug && p.image)?.image || ''
    group.categories.push({ slug: category.slug, label: category.name, image })
    if (!group.image && image) group.image = image
  }
  for (const [slug, image] of Object.entries(groupImages)) if (groups[slug] && image) groups[slug].image = image
  return groups
}

export function CollectionCards({ entries, group, Arrow }) {
  return <div className={'collection-grid browse-grid ' + (entries.length === 2 ? 'two-columns ' : '') + (group ? 'group-cards' : '')}>
    {entries.map(entry => {
      const href = group ? '#/collections/' + group + '/' + entry.slug : '#/collections/' + entry.slug
      return <a className="collection-card" href={href} key={entry.slug}>
        {entry.image ? <img src={entry.image} alt=""/> : <span className="image-placeholder">Photo à venir</span>}
        <span className="collection-label"><strong>{entry.label}</strong><span className="round-arrow"><Arrow name="arrow" size={19}/></span></span>
      </a>
    })}
  </div>
}

export function CollectionBrowser({ route, groups, products, status, reload, renderProduct, Arrow }) {
  const [, , groupSlug, categorySlug] = route.split('/')
  const group = groups[groupSlug]
  const category = group?.categories.find(c => c.slug === categorySlug)
  const invalid = (groupSlug && !group) || (categorySlug && !category)
  const entries = Object.values(groups)
  const list = category ? products.filter(p => p.category_slug === category.slug) : []
  if (status === 'loading') return <section className="browse-page"><div className="browse-inner">Chargement du catalogue…</div></section>
  if (status === 'error') return <section className="browse-page"><div className="browse-inner">Catalogue indisponible. <button onClick={reload}>Réessayer</button></div></section>
  if (invalid) return <section className="browse-page wrap"><h2>Collection introuvable</h2><a href="#/collections">Retour aux collections</a></section>
  return <section className="browse-page">
    <div className="browse-inner">
      <nav className="breadcrumbs" aria-label="Fil d’Ariane">
        <a href={group ? '#/collections' : '#collections'}>← &nbsp;Collections</a>
        {group && <><span>/</span><a href={'#/collections/' + groupSlug}>{group.label}</a></>}
        {category && <><span>/</span><span>{category.label}</span></>}
      </nav>
      <div className="section-heading browse-heading">
        <div className="eyebrow">{category ? 'Collection ' + group.label : 'Le vestiaire Dream Story'}</div>
        <h1>{category?.label || group?.label || 'Nos collections'}</h1>
        <p>{category ? list.length + (list.length === 1 ? ' article' : ' articles') : 'Choisissez une catégorie pour découvrir les pièces.'}</p>
      </div>
      {!category && (entries.length || group ? <CollectionCards entries={group ? group.categories : entries} group={group ? groupSlug : null} Arrow={Arrow}/> : <p>Aucune collection pour le moment.</p>)}
      {category && <div className="product-grid browse-products">
        {!list.length && <p>Aucun produit dans cette catégorie pour le moment.</p>}
        {list.map(renderProduct)}
      </div>}
    </div>
  </section>
}
