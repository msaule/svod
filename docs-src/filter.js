const q = document.querySelector('input'), mode = document.querySelector('select')
if (q && mode) {
  const args = new URLSearchParams(location.search)
  q.value = args.get('q') || ''
  mode.value = args.get('access') || ''
  function filter() {
    let count = 0
    for (const item of document.querySelectorAll('article')) {
      item.hidden = !!((mode.value && item.dataset.access !== mode.value) ||
        !item.dataset.text.toLowerCase().includes(q.value.trim().toLowerCase()))
      if (!item.hidden) count++
    }
    document.querySelector('output').textContent = count + ' / 4'
    const switcher = document.querySelector('[hreflang]')
    switcher.href = switcher.dataset.page + '?' + new URLSearchParams({q:q.value,access:mode.value})
  }
  q.oninput = mode.onchange = filter
  q.closest('.filters').hidden = false
  filter()
}
