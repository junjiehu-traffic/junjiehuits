'use strict';
const root = document.documentElement;
const zh = root.lang === 'zh-CN';
root.classList.add('js-ready');
const themeToggle = document.querySelector('#theme-toggle');
function updateTheme() {
  const dark = root.dataset.theme === 'dark';
  document.querySelector('meta[name="theme-color"]').content = getComputedStyle(root).getPropertyValue('--bg').trim();
  themeToggle.setAttribute('aria-pressed', String(dark));
  themeToggle.setAttribute('aria-label', zh ? (dark ? '切换至浅色主题' : '切换至深色主题') : (dark ? 'Switch to light theme' : 'Switch to dark theme'));
}
updateTheme();
themeToggle.addEventListener('click', () => {
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('theme', root.dataset.theme); } catch (_) { /* Optional preference. */ }
  updateTheme();
});

const menuToggle = document.querySelector('#menu-toggle');
const menu = document.querySelector('#mobile-nav');
function setMenu(open) {
  menu.hidden = !open;
  menuToggle.setAttribute('aria-expanded', String(open));
  menuToggle.setAttribute('aria-label', zh ? (open ? '收起导航' : '展开导航') : (open ? 'Close navigation' : 'Open navigation'));
}
function closeMenu() { setMenu(false); }
menuToggle.addEventListener('click', () => setMenu(menu.hidden));
menu.addEventListener('click', e => {
  const link = e.target.closest('a');
  if (!link) return;
  closeMenu();
  const section = document.getElementById(link.hash.slice(1));
  section.tabIndex = -1;
  section.focus({preventScroll: true});
});
document.querySelector('.site-header').addEventListener('focusout', e => {
  if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) closeMenu();
});
document.addEventListener('click', e => { if (!e.target.closest('.site-header')) closeMenu(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !menu.hidden) { closeMenu(); menuToggle.focus(); } });
matchMedia('(min-width:1001px)').addEventListener('change', e => { if (e.matches) closeMenu(); });

// Both editions use identical paper IDs, topic IDs and filter semantics.
const papers = [...document.querySelectorAll('.paper')];
const publicationGroups = [...document.querySelectorAll('.publication-group')].map(element => ({
  element, papers: [...element.querySelectorAll('.paper')], count: element.querySelector('.publication-group-count')
}));
const search = document.querySelector('#publication-search');
const year = document.querySelector('#year-filter');
const topicButtons = [...document.querySelectorAll('[data-filter]')];
const resultCount = document.querySelector('#result-count');
const reset = document.querySelector('#reset-filters');
let topic = 'all';
const normalize = text => text.normalize('NFKC').toLocaleLowerCase().replace(/\s+/g, ' ').trim();
const index = publicationGroups.flatMap(group => {
  const area = group.element.querySelector('h3').textContent;
  return group.papers.map(paper => ({paper, text: normalize([area, paper.querySelector('.paper-authors').textContent, paper.querySelector('.detail-content')?.textContent, paper.dataset.citation].join(' '))}));
});
const languageLinks = [...document.querySelectorAll('.language-link')];
function syncLanguageLinks() {
  for (const link of languageLinks) {
    const destination = new URL(link.href);
    destination.search = '';
    if (topic !== 'all') destination.searchParams.set('topic', topic);
    if (year.value !== 'all') destination.searchParams.set('year', year.value);
    if (search.value) destination.searchParams.set('q', search.value);
    destination.hash = location.hash;
    link.href = destination.href;
  }
}
function applyFilters() {
  const terms = normalize(search.value).split(' ').filter(Boolean);
  let visible = 0;
  index.forEach(({paper, text}) => {
    const matches = (topic === 'all' || paper.dataset.topic === topic) &&
      (year.value === 'all' || paper.dataset.year === year.value) && terms.every(term => text.includes(term));
    paper.hidden = !matches;
    if (matches) visible++;
  });
  publicationGroups.forEach(group => {
    const matches = group.papers.filter(paper => !paper.hidden).length;
    group.element.hidden = matches === 0;
    const count = matches === group.papers.length ? String(matches) : `${matches} / ${group.papers.length}`;
    group.count.textContent = zh ? `${count} 篇论文` : `${count} ${group.papers.length === 1 ? 'publication' : 'publications'}`;
  });
  resultCount.textContent = zh ? `显示 ${visible} / ${papers.length} 篇论文` : `Showing ${visible} of ${papers.length} publications`;
  document.querySelector('#empty-results').hidden = visible !== 0;
  reset.hidden = topic === 'all' && year.value === 'all' && !search.value;
  topicButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === topic)));
  const url = new URL(location.href);
  ['topic', 'year', 'q'].forEach(key => url.searchParams.delete(key));
  if (topic !== 'all') url.searchParams.set('topic', topic);
  if (year.value !== 'all') url.searchParams.set('year', year.value);
  if (search.value) url.searchParams.set('q', search.value);
  if (document.getElementById(url.hash.slice(1))?.closest('.paper[hidden], .publication-group[hidden]')) {
    url.hash = 'publications';
  }
  if (location.protocol !== 'file:' && url.href !== location.href) history.replaceState(null, '', url);
  syncLanguageLinks();
}
const catalogue = document.querySelector('#publications');
const catalogueAside = document.querySelector('.catalogue-aside');
function filterFromTools() {
  const railIsPinned = getComputedStyle(catalogueAside).position === 'sticky' && catalogue.getBoundingClientRect().top < 0;
  applyFilters();
  if (railIsPinned) catalogue.scrollIntoView({behavior: 'instant'});
}
search.addEventListener('input', filterFromTools);
year.addEventListener('change', filterFromTools);
topicButtons.forEach(button => button.addEventListener('click', () => { topic = button.dataset.filter; filterFromTools(); }));
reset.addEventListener('click', () => { topic = 'all'; year.value = 'all'; search.value = ''; filterFromTools(); search.focus(); });
document.querySelectorAll('[data-research]').forEach(link => link.addEventListener('click', () => {
  // Research cards navigate the full grouped list, including after a filtered search.
  topic = 'all'; year.value = 'all'; search.value = ''; applyFilters();
}));
const params = new URLSearchParams(location.search);
if (topicButtons.some(button => button.dataset.filter === params.get('topic'))) topic = params.get('topic');
if ([...year.options].some(option => option.value === params.get('year'))) year.value = params.get('year');
search.value = params.get('q') || '';
applyFilters();
window.addEventListener('hashchange', syncLanguageLinks);

// Native dialogs supply keyboard focus containment and Escape handling.
const paperDialog = document.querySelector('#paper-dialog');
const wechatDialog = document.querySelector('#wechat-dialog');
let dialogTrigger;
function openDialog(dialog, trigger) {
  dialogTrigger = trigger;
  dialog.showModal();
  document.body.classList.add('dialog-open');
  dialog.scrollTop = 0;
  dialog.querySelector('.dialog-close').focus();
}
for (const dialog of [paperDialog, wechatDialog]) {
  dialog.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    document.body.classList.remove('dialog-open');
    if (dialogTrigger?.isConnected) dialogTrigger.focus();
  });
}
function showPaper(paper, trigger) {
  const body = paperDialog.querySelector('.dialog-body');
  body.replaceChildren();
  const title = document.createElement('h2');
  title.lang = 'en';
  title.id = 'dialog-paper-title';
  paperDialog.setAttribute('aria-labelledby', title.id);
  title.textContent = paper.querySelector('.paper-title').textContent;
  body.append(paper.querySelector('.paper-venue').cloneNode(true), title, paper.querySelector('.paper-authors').cloneNode(true));
  for (const selector of ['.paper-bibliographic', '.paper-status']) {
    const element = paper.querySelector(selector);
    if (element) body.append(element.cloneNode(true));
  }
  const actions = paper.querySelector('.paper-actions').cloneNode(true);
  actions.querySelector('.copy-citation').addEventListener('click', event => copyCitation(paper, event.currentTarget));
  const overview = paper.querySelector('.detail-content').cloneNode(true);
  const overviewHeading = document.createElement('h3');
  overviewHeading.textContent = overview.querySelector('h5').textContent;
  overview.querySelector('h5').replaceWith(overviewHeading);
  body.append(actions);
  body.append(overview);
  openDialog(paperDialog, trigger);
}
papers.forEach(paper => {
  const summary = paper.querySelector('summary');
  if (summary && paperDialog.showModal) {
    summary.setAttribute('aria-haspopup', 'dialog');
    summary.addEventListener('click', event => {
      event.preventDefault();
      showPaper(paper, event.currentTarget);
    });
  }
  paper.querySelector('.copy-citation').addEventListener('click', event => copyCitation(paper, event.currentTarget));
});
document.querySelector('.wechat-link').addEventListener('click', event => {
  if (!wechatDialog.showModal) return;
  event.preventDefault();
  openDialog(wechatDialog, event.currentTarget);
});
let toastTimer;
function toast(message) {
  const el = document.querySelector('#toast');
  el.textContent = message; el.classList.add('visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('visible'), 2600);
}
async function copyCitation(paper, button) {
  const text = paper.dataset.citation;
  try {
    await navigator.clipboard.writeText(text);
    if (!button.dataset.label) button.dataset.label = button.innerHTML;
    button.textContent = zh ? '引用已复制' : 'Citation copied';
    setTimeout(() => { if (button.isConnected) button.innerHTML = button.dataset.label; }, 2400);
    toast(zh ? '引用已复制' : 'Citation copied');
  } catch (_) {
    // Allow manual copying when file:// or browser policy blocks the clipboard.
    const parent = button.closest('.dialog-body') || paper.querySelector('.paper-content');
    let field = parent.querySelector('.citation-fallback');
    if (!field) {
      field = document.createElement('textarea'); field.className = 'citation-fallback'; field.readOnly = true;
      field.setAttribute('aria-label', zh ? '论文引用' : 'Publication citation'); parent.append(field);
    }
    field.value = text; field.focus(); field.select();
    toast(zh ? '请选中并复制下方引用。' : 'Select and copy the citation below.');
  }
}
const anchors = [...document.querySelectorAll('.desktop-nav a, .mobile-nav a')];
const sections = [...document.querySelectorAll('main > section[id]')];
const back = document.querySelector('.back-to-top');
let scrolling = false;
function updateScroll() {
  let active = sections[0];
  for (const section of sections) if (section.getBoundingClientRect().top < 180) active = section;
  if (scrollY + innerHeight >= document.documentElement.scrollHeight - 2) active = sections.at(-1);
  for (const anchor of anchors) {
    if (anchor.hash === `#${active.id}`) anchor.setAttribute('aria-current', 'location');
    else anchor.removeAttribute('aria-current');
  }
  back.hidden = scrollY < 500; scrolling = false;
}
window.addEventListener('scroll', () => { if (!scrolling) { scrolling = true; requestAnimationFrame(updateScroll); } }, {passive:true});
updateScroll();
back.addEventListener('click', () => {
  document.querySelector('.wordmark').focus({preventScroll:true});
  window.scrollTo({top:0, behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'});
});
