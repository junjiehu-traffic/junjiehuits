"""Build both static language editions using DOI and external article links."""
from pathlib import Path
from html import escape, unescape
from datetime import date
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'frontend/data/content.json').read_text(encoding='utf-8'))
UPDATED = date.fromisoformat(DATA['updated'])
BASE = 'https://junjiehu-traffic.github.io/junjiehuits/frontend/'
SCHOLAR = 'https://scholar.google.com/citations?user=inxYJLEAAAAJ&hl=en'
ASSETS = (
    'favicon.svg', 'profile-anime.png', 'images/previews/portrait-320.jpg',
    'images/previews/portrait-640.jpg', 'wechat.jpg', 'JunjieHu_CV.pdf',
    'css/style.css', 'js/main.js', 'js/theme.js', 'js/waves.js', 'data/content.json',
    'fonts/barlow-400.woff2', 'fonts/barlow-500.woff2', 'fonts/barlow-600.woff2', 'fonts/heading-zh-500.woff2',
    'images/areas/area-0.svg', 'images/areas/area-1.svg', 'images/areas/area-2.svg', 'images/areas/area-3.svg',
    'projects/jam-absorber/index.html', 'projects/jam-absorber/index_en.html', 'projects/jam-absorber/preview.jpg',
    'projects/jam-absorber/still-aerial.jpg', 'projects/jam-absorber/still-dusk.jpg',
    'projects/jam-absorber/still-cabin.jpg', 'projects/jam-absorber/still-cabin-en.jpg',
    'projects/crash-seismology/index.html', 'projects/crash-seismology/index_en.html',
    'projects/crash-seismology/preview.jpg', 'projects/crash-seismology/preview-en.jpg',
    'projects/crash-seismology/still-record.jpg', 'projects/crash-seismology/still-record-en.jpg',
    'projects/crash-seismology/still-risk.jpg', 'projects/crash-seismology/still-risk-en.jpg',
    'projects/crash-seismology/still-causes.jpg', 'projects/crash-seismology/still-causes-en.jpg',
)
# 个人尝试：封面与三张小图，按语言列出文件名（不含扩展名）。文字在 UI 字典的 project_items 里，顺序一致。
PROJECTS = (
    {'dir': 'jam-absorber',
     'en': ('preview', 'still-aerial', 'still-dusk', 'still-cabin-en'),
     'zh': ('preview', 'still-aerial', 'still-dusk', 'still-cabin')},
    {'dir': 'crash-seismology',
     'en': ('preview-en', 'still-record-en', 'still-risk-en', 'still-causes-en'),
     'zh': ('preview', 'still-record', 'still-risk', 'still-causes')},
)
UI = {
    'en': {
        'name': 'Junjie Hu', 'other': '胡俊杰', 'title': 'Junjie Hu | Transportation Research · Tsinghua University',
        'about': 'About', 'news': 'News', 'research': 'Research', 'publications': 'Publications', 'experience': 'Experience', 'honors': 'Honors',
        'projects': 'Personal projects', 'project_nav': 'Projects',
        'project_items': [
            {'title': 'Jam Absorber', 'alias': '吞波者 12.0',
             'body': ['What happens if you slow down before reaching a traffic jam? Drive the blue car, then compare the traffic behind you with a simulation in which you never intervened.',
                      'It has 12 traffic scenarios, plus an open lab and batch runs whose data you can export.'],
             'launch': 'Try Jam Absorber', 'other': '中文版',
             'help': 'On a computer, hold W to accelerate, S to brake, and press A or D to change lanes. Phones and tablets get on-screen pedals.',
             'stills': [('Aerial view', 'Aerial view of the ring road, with cars queuing on the left side of the curve.'),
                        ('Evening rush', 'The blue car at dusk among evening traffic.'),
                        ('From the driver’s seat', 'Driver’s view with mirrors, speed display and a live map of the ring road.')]},
            {'title': 'Shenzhen Crash Seismology', 'alias': '深圳事故地震学',
             'body': ['After one crash, is another likely on the same stretch of road? This project borrows the way seismologists read aftershocks to look again at 237,000 road crashes in Shenzhen from 2014 to 2016.',
                      'On expressways, the same kilometre is still 8 times as risky as usual 20 to 30 minutes after a crash. A watch desk marks the segments to guard in the next hour, and the method was tested on crashes from 2016.'],
             'launch': 'Open Crash Seismology', 'other': '中文版',
             'help': 'On the watch desk, change the time and weather or place a crash on the map, then watch the risk fade. The page holds only grouped counts with random noise added, never original crash records.',
             'stills': [('Three-year record', 'Weekly traces for 2014, with magenta peaks where crashes ran well above the usual level.'),
                        ('Risk after a crash', 'Heat map of crash risk by distance and time after a crash, darkest at the crash site.'),
                        ('What drives each road’s crashes', 'Stacked bars splitting each expressway’s crashes into aftershocks, rain, holidays, pile-ups and the everyday base.')]},
        ],
        'wave_label': 'Time–space diagram of cars in one lane, computed with a car-following model. One car brakes hard and a stop-and-go wave travels backwards through the traffic behind it.',
        'wave_x': 'Right: time, 3 min', 'wave_y': 'Up: direction of travel, 1 km',
        'wave_text': 'Each line is one car, and red is where it almost stops. One hard brake sends a wave back through everyone behind. Let the blue car, seven back, ease off early, or click anywhere to brake another car.',
        'wave_modes': ['Do nothing', 'Blue car eases off'], 'wave_result': 'vehicle-seconds stopped',
        'new_tab': 'opens in a new tab',
        'external': {'publisher': 'Publisher PDF', 'preprint': 'SSRN preprint PDF', 'author_site': 'PDF on co-author’s site'},
        'eyebrow': 'Transportation research', 'profile_label': 'Academic profile',
        'updated': 'Last updated', 'date': UPDATED.strftime('%B %d, %Y').replace(' 0', ' '),
        'lang': '中文', 'lang_code': 'zh-CN', 'other_page': 'index_cn.html',
        'email': 'Email', 'scholar': 'Google Scholar', 'cv': 'Curriculum vitae', 'wechat': 'WeChat',
        'wechat_title': 'Connect on WeChat', 'wechat_hint': 'Scan the QR code to add me on WeChat.',
        'nav': 'Main navigation', 'menu': 'Open navigation', 'theme': 'Switch color theme', 'skip': 'Skip to content',
        'close': 'Close', 'top': 'Back to top', 'view': 'Explore papers', 'all': 'All research', 'year': 'Year', 'all_years': 'All years',
        'search': 'Search publications', 'placeholder': 'Title, author or keyword', 'reset': 'Reset filters',
        'result': 'Showing all {count} publications', 'empty': 'No publications match your filters.',
        'browse_papers': 'Browse publications', 'research_contents': 'Research areas', 'paper_count': '{count} publications',
        'order_note': 'Newest first within each research area.',
        'note': '* Corresponding author. Years follow journal issues where available. External publisher links may require a subscription.',
        'preview': 'Research overview', 'contribution': 'Research summary',
        'paper': 'Paper', 'cite': 'Copy citation', 'copied': 'Citation copied', 'copy_failed': 'Select and copy the citation below.',
        'honor_label': 'Selected · October 2026',
        'honor': 'CAST Young Science and Technology Talent Cultivation Program',
        'honor_sub': 'Special Program for Doctoral Students',
        'honor_org': 'China Association for Science and Technology (CAST)',
        'news_honor': 'Selected for the CAST Young Science and Technology Talent Cultivation Program — Special Program for Doctoral Students.',
        'news_phd': 'Began Ph.D. studies in the <strong>Department of Civil Engineering, Tsinghua University</strong>, advised by Prof. Ruimin Li.',
        'news_grad': 'Named an <strong>Outstanding Graduate of Hunan Province</strong>.',
        'topics_short': ['Traffic modeling', 'Traffic safety', 'Driving behavior', 'Other explorations'],
        'topic_desc': ['Reconstructing traffic states from sparse observations and predicting regional crash risk.', 'Studying traffic conflicts, crash severity and how crash-risk predictions transfer across cities.', 'Using vehicle trajectories to study car-following responses and differences in driving style.', 'Studying road networks, traffic signal control and public electric vehicle charging.'],
        'contact': 'Contact', 'contact_text': 'For questions about my papers or research collaborations, email me.',
        'footer': 'Transportation research · Tsinghua University', 'inspired': 'Design inspiration',
    },
    'zh': {
        'name': '胡俊杰', 'other': 'Junjie Hu', 'title': '胡俊杰 | 交通运输研究 · 清华大学',
        'about': '关于', 'news': '动态', 'research': '研究', 'publications': '论文', 'experience': '经历', 'honors': '荣誉',
        'projects': '个人尝试', 'project_nav': '个人尝试',
        'project_items': [
            {'title': '吞波者', 'alias': 'Jam Absorber 12.0',
             'body': ['前车急刹，如果你提前减速，堵车还会往后传吗？试着驾驶蓝色小车，再和没有干预的车流对比，看看后面的车少停了多久。',
                      '内有 12 个交通场景，也能自由调参、做批量实验并导出数据。'],
             'launch': '体验吞波者', 'other': 'English version',
             'help': '电脑上按住 W 加速、S 减速，A 和 D 换道；手机和平板用屏幕上的踏板。',
             'stills': [('航拍', '环形高架的航拍画面，车辆沿弯道行驶。'),
                        ('晚高峰', '傍晚车流中的蓝色小车。'),
                        ('驾驶座视角', '驾驶座视角，可见后视镜、车速表和环路实时地图。')]},
            {'title': '深圳事故地震学', 'alias': 'Shenzhen Crash Seismology',
             'body': ['一起事故之后，同一路段会不会很快再出一起？这个项目借用地震学看余震的方法，重读深圳 2014–2016 年的 23.7 万起交通事故。',
                      '高速和快速路上出事故 20–30 分钟后，同一公里的风险仍是平时的 8 倍。预警台会标出接下来一小时最该守的路段，方法用 2016 年的事故检验过。'],
             'launch': '打开事故地震学', 'other': 'English version',
             'help': '在预警台改钟点和天气，或在地图上放一起事故，看风险怎样消退。页面只有加过随机数的汇总数据，不含原始事故记录。',
             'stills': [('三年事故记录', '2014 年逐周事故记录线，事故明显偏多的时段向上跳起并染成洋红。'),
                        ('事故后的风险', '事故后不同时间、不同距离的风险热图，事故点颜色最深。'),
                        ('每条路的事故来源', '堆叠条形图，把每条高速的事故拆成余震、雨天、假期、连环登记和平时基数。')]},
        ],
        'wave_label': '用跟驰模型算出的一条车道的时空图。一辆车急刹后，停车波沿后方车流向后传播。',
        'wave_x': '向右：时间，3 分钟', 'wave_y': '向上：行驶方向，1 公里',
        'wave_text': '每条线是一辆车，红色处几乎停住。只是一脚急刹，停车波就会一路向后传。再试试让后面第七辆的蓝车提前减速。点图中任意位置，可以换一辆车急刹。',
        'wave_modes': ['不干预', '蓝车提前减速'], 'wave_result': '累计停滞（车·秒）',
        'new_tab': '在新标签页打开',
        'external': {'publisher': '出版社 PDF', 'preprint': 'SSRN 预印本 PDF', 'author_site': '合著者网站 PDF'},
        'eyebrow': '交通运输研究', 'profile_label': '学术主页',
        'updated': '最近更新', 'date': f'{UPDATED.year}年{UPDATED.month}月{UPDATED.day}日',
        'lang': 'English', 'lang_code': 'en', 'other_page': 'index.html',
        'email': '电子邮箱', 'scholar': '谷歌学术', 'cv': '个人简历', 'wechat': '微信',
        'wechat_title': '微信联系', 'wechat_hint': '扫描二维码添加微信，交流研究与想法。',
        'nav': '主导航', 'menu': '展开导航', 'theme': '切换明暗主题', 'skip': '跳转至正文',
        'close': '关闭', 'top': '返回顶部', 'view': '查看相关论文', 'all': '全部方向', 'year': '年份', 'all_years': '全部年份',
        'search': '检索学术论文', 'placeholder': '标题、作者或关键词', 'reset': '重置筛选',
        'result': '显示全部 {count} 篇论文', 'empty': '没有符合当前筛选条件的论文。',
        'browse_papers': '浏览研究论文', 'research_contents': '研究方向', 'paper_count': '{count} 篇论文',
        'order_note': '各研究方向内按发表年份倒序展示。',
        'note': '* 表示通讯作者。已有卷期的论文按卷期年份列示。出版社外链可能需要访问权限。',
        'preview': '研究概览', 'contribution': '研究概述',
        'paper': '论文链接', 'cite': '复制引用', 'copied': '引用已复制', 'copy_failed': '请选中并复制下方引用。',
        'honor_label': '2026年10月 · 入选',
        'honor': '中国科协青年科技人才培育工程', 'honor_sub': '博士生专项计划',
        'honor_org': '中国科学技术协会',
        'news_honor': '入选中国科协青年科技人才培育工程博士生专项计划。',
        'news_phd': '进入<strong>清华大学土木工程系</strong>攻读博士学位，师从李瑞敏教授。',
        'news_grad': '获评<strong>湖南省优秀毕业生</strong>。',
        'topics_short': ['交通时空数据建模', '交通安全', '驾驶行为', '其他研究尝试'],
        'topic_desc': ['从稀疏观测重构交通状态，预测区域事故风险，分析事故的时空关联。', '研究交通冲突、人员伤害及车辆损伤程度，探索事故风险预测的跨城市迁移。', '从车辆轨迹分析驾驶人如何跟驰、调整车速，以及驾驶风格有何差异。', '探索道路网络形态、路网动态分区、交通信号控制与公共电动汽车充电行为。'],
        'contact': '学术交流', 'contact_text': '欢迎来信讨论论文或研究合作。',
        'footer': '交通运输研究 · 清华大学', 'inspired': '设计参考',
    }
}
ICONS = {
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
    'file': '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>',
    'scholar': '<path d="m2 9 10-6 10 6-10 6zM6 12v5c4 3 8 3 12 0v-5M22 9v7"/>',
    'chat': '<path d="M21 11a9 9 0 0 1-9 9 11 11 0 0 1-4-.8L3 21l1.8-5A9 9 0 1 1 21 11Z"/><path d="M8 11h.01M12 11h.01M16 11h.01"/>',
    'moon': '<path d="M20.8 13A9 9 0 0 1 11 3.2 9 9 0 1 0 20.8 13Z"/>',
    'arrow': '<path d="M5 12h14m-5-5 5 5-5 5"/>',
    'search': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
    'menu': '<path d="M4 6h16M4 12h16M4 18h16"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M19 5l-1.5 1.5m-11 11L5 19"/>',
    'close': '<path d="m6 6 12 12M6 18 18 6"/>',
    'award': '<circle cx="12" cy="8" r="5"/><path d="m8 12-2 9 6-3 6 3-2-9"/>',
    'copy': '<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V3H3v13h5"/>',
    'link': '<path d="M14 3h7v7M21 3 10 14M10 3H4v17h17v-6"/>',
    'github': '<path d="M9 19c-4 1-4-2-6-2m12 4v-4a3 3 0 0 0-1-2c3 0 6-1 6-5a4 4 0 0 0-1-3 4 4 0 0 0 0-4s-1 0-3 1a11 11 0 0 0-6 0C8 3 7 3 7 3a4 4 0 0 0 0 4 4 4 0 0 0-1 3c0 4 3 5 6 5a3 3 0 0 0-1 2v4"/>',
}

MARK = '<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="13" fill="#0b4db3"/><path d="M10 38 22 28H31L54 9M10 51 28 36H37L54 22M10 64 34 44H43L54 35" fill="none" stroke="#fff" stroke-width="4.6" stroke-linejoin="round"/></svg>'

def icon(name):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'

def area_figure(i):
    """Inline the small figure so that it follows the colour theme."""
    return (ROOT / f'frontend/images/areas/area-{i}.svg').read_text(encoding='utf-8').strip()

def heading(key, u, extra=''):
    label = u['research_contents'] if key == 'research' else u[key]
    return f'<div class="section-heading"><h2 id="heading-{key}">{label}</h2>{extra}</div>'

def paper(p, u):
    title = escape(p['title'])
    byline = p.get('full_authors', p['authors'])
    name = 'Junjie Hu' if 'full_authors' in p else 'Hu, J.'
    marker = '*' if p.get('corresponding') else ''
    authors = escape(byline).replace(name, f'<strong>{name}</strong>{marker}', 1)
    link = f'<a class="doi" href="{escape(p["url"])}" target="_blank" rel="noopener" aria-label="DOI · {title}">{icon("link")}DOI</a>'
    external = DATA['pdf_links'].get(p['doi'])
    if external:
        label = u['external'][external['type']]
        link += f'<a class="external-pdf" href="{escape(external["url"])}" target="_blank" rel="noopener" aria-label="{label} · {title}">{icon("file")}{label}</a>'
    issue = p.get('issue', '')
    volume = p.get('volume', '') + ((f', {issue}' if issue.startswith('Part ') else f'({issue})') if issue else '')
    locator = ', '.join(x for x in [volume, p.get('page', '')] if x)
    bibliographic = f', <span class="paper-bibliographic">{escape(locator)}</span>' if locator else ''
    status = f'<span class="paper-status">{escape(p["status"])}</span>' if p.get('status') else ''
    citation = f'{p["authors"].replace("*", "")} ({p["year"]}). {p["title"].rstrip(".")}. {p["journal"]}' + (f', {locator}' if locator else '') + f'. {p["url"]}'
    summary_body = f"<h5>{u['contribution']}</h5><p>{p['contribution_html']}</p>" if p.get('contribution_html') else ''
    details = f"""<details class="paper-details"><summary>{u['preview']} {icon('arrow')}</summary><div class="detail-content">{summary_body}</div></details>""" if summary_body else ''
    return f'''<article class="paper" id="paper-{p['id']}" data-topic="{p['topic']}" data-year="{p['year']}" data-citation="{escape(citation)}">
      <time class="paper-year" datetime="{p['year']}">{p['year']}</time>
      <div class="paper-body">
        <h4 class="paper-title" lang="en"><a href="{escape(p['url'])}" target="_blank" rel="noopener">{escape(p['title'])}</a></h4>
        <p class="paper-authors" lang="en">{authors}</p>
        <p class="paper-venue"><span class="paper-journal" lang="en">{escape(p['journal'])}</span>{bibliographic}{status}</p>
        <div class="paper-controls">
          {details}
          <div class="paper-actions">{link}<button class="copy-citation enhanced" type="button" aria-label="{u['cite']} · {title}">{icon('copy')}{u['cite']}</button></div>
        </div>
      </div></article>'''

def project(meta, item, u, lang):
    folder = f'projects/{meta["dir"]}'
    # The hash fixes the interface language even if the visitor switched it last time.
    zh, en = f'{folder}/index.html#zh', f'{folder}/index_en.html#en'
    page, other = (en, zh) if lang == 'en' else (zh, en)
    cover, *shots = meta[lang]
    key = meta['dir']
    stills = ''.join(f'<li><img src="{folder}/{name}.jpg?v={DATA["revision"]}" alt="{escape(alt)}" width="800" height="450" loading="lazy" decoding="async">{label}</li>' for name, (label, alt) in zip(shots, item['stills'], strict=True))
    body = ''.join(f'<p>{text}</p>' for text in item['body'])
    return f'''<article class="project" id="project-{key}">
      <a class="project-shot" href="{page}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"><img src="{folder}/{cover}.jpg?v={DATA['revision']}" alt="" width="1600" height="900" loading="lazy" decoding="async"></a>
      <div class="project-info">
        <h3>{item['title']} <span lang="{u['lang_code']}">{item['alias']}</span></h3>
        {body}
        <div class="project-action">
          <a class="button primary" href="{page}" target="_blank" rel="noopener" aria-describedby="help-{key}">{item['launch']}{icon('link')}<span class="sr-only"> ({u['new_tab']})</span></a>
          <a class="button" href="{other}" hreflang="{u['lang_code']}" lang="{u['lang_code']}" target="_blank" rel="noopener">{item['other']}</a>
        </div>
        <p class="project-help" id="help-{key}">{item['help']}</p>
      </div>
      <ul class="project-stills">{stills}</ul>
    </article>'''

def build(lang):
    u, d = UI[lang], DATA['languages'][lang]
    html_lang, filename = ('en', 'index.html') if lang == 'en' else ('zh-CN', 'index_cn.html')
    desc = ' '.join(unescape(re.sub('<[^>]+>', '', d['bio_html'])).split())
    nav_keys = ('about', 'research', 'publications', 'news', 'experience', 'honors', 'projects')
    nav = ''.join(f'<a href="#{key}">{u["project_nav"] if key == "projects" else u[key]}</a>' for key in nav_keys)
    count = len(d['publications'])
    years = ''.join(f'<option>{year}</option>' for year in sorted({p['year'] for p in d['publications']}, reverse=True))
    filters = f'<button type="button" data-filter="all" aria-pressed="true">{u["all"]}<span>{count}</span></button>'
    areas = []
    groups = []
    for i, title in enumerate(d['topics']):
        entries = sorted((p for p in d['publications'] if p['topic'] == i), key=lambda p:(p['year'], p['sort_date']), reverse=True)
        group_count = u['paper_count'].format(count=len(entries))
        areas.append(f'''<a class="research-item" href="#publication-group-{i}" data-research="{i}">
          {area_figure(i)}<h3>{escape(title)}</h3><p>{u["topic_desc"][i]}</p>
          <span class="research-link">{group_count} {icon("arrow")}</span></a>''')
        filters += f'<button type="button" data-filter="{i}" aria-pressed="false">{u["topics_short"][i]}<span>{len(entries)}</span></button>'
        group_papers = ''.join(paper(p, u) for p in entries)
        groups.append(f'''<section class="publication-group" id="publication-group-{i}" data-group="{i}" aria-labelledby="publication-group-title-{i}">
          <div class="publication-group-heading"><h3 id="publication-group-title-{i}">{escape(title)}</h3><div class="publication-group-meta"><span class="publication-group-count">{group_count}</span><a class="group-return" href="#research">{u['research_contents']} <span aria-hidden="true">↑</span></a></div></div>
          <div class="publication-group-papers">{group_papers}</div>
        </section>''')
    pubs = ''.join(groups)
    honors = d['honors_html'].replace('<h3>Scholarships</h3>', '<h3>Scholarships &amp; distinctions</h3>').replace('<h3>奖学金</h3>', '<h3>奖学金与综合荣誉</h3>')
    projects = ''.join(project(meta, item, u, lang) for meta, item in zip(PROJECTS, u['project_items'], strict=True))
    person = {'@context':'https://schema.org','@type':'Person','name':'Junjie Hu','alternateName':'胡俊杰','url':BASE,'image':BASE+'profile-anime.png','jobTitle':'Ph.D. Student','affiliation':{'@type':'CollegeOrUniversity','name':'Tsinghua University'},'sameAs':[SCHOLAR,'https://github.com/junjiehu-traffic']}
    page = f'''<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{u['title']}</title><meta name="description" content="{escape(desc)}">
  <meta name="theme-color" content="#f8fafb"><meta property="og:type" content="profile">
  <meta property="og:title" content="{u['title']}"><meta property="og:description" content="{escape(desc)}">
  <meta property="og:image" content="{BASE}profile-anime.png"><meta property="og:url" content="{BASE}{filename}">
  <meta property="og:locale" content="{'en_US' if lang == 'en' else 'zh_CN'}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="{BASE}{filename}">
  <link rel="alternate" hreflang="en" href="{BASE}index.html"><link rel="alternate" hreflang="zh-CN" href="{BASE}index_cn.html"><link rel="alternate" hreflang="x-default" href="{BASE}">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="preload" href="fonts/barlow-600.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="css/style.css?v={DATA['revision']}">
  <script src="js/theme.js?v={DATA['revision']}"></script>
  <script type="application/ld+json">{json.dumps(person, ensure_ascii=False)}</script>
  <script src="js/main.js?v={DATA['revision']}" defer></script>
  <script src="js/waves.js?v={DATA['revision']}" defer></script>
</head>
<body>
<a class="skip-link" href="#main">{u['skip']}</a>
<header class="site-header"><div class="header-inner">
  <a class="wordmark" href="#about" aria-label="{u['name']} · {u['profile_label']}">{MARK}{u['name']}</a>
  <nav class="desktop-nav" aria-label="{u['nav']}">{nav}</nav>
  <div class="header-actions">
    <a class="language-link" href="{u['other_page']}" hreflang="{u['lang_code']}" lang="{u['lang_code']}">{u['lang']}</a>
    <button class="icon-button enhanced" id="theme-toggle" type="button" aria-label="{u['theme']}" aria-pressed="false">{icon('moon')}{icon('sun')}</button>
    <button class="icon-button menu-toggle enhanced" id="menu-toggle" type="button" aria-label="{u['menu']}" aria-expanded="false" aria-controls="mobile-nav">{icon('menu')}</button>
  </div>
</div><nav id="mobile-nav" class="mobile-nav" aria-label="{u['nav']}" hidden>{nav}</nav>
<noscript><nav class="fallback-nav" aria-label="{u['nav']}">{nav}</nav></noscript></header>
<main id="main" class="page-layout" tabindex="-1">
  <section id="about" class="profile-hero" aria-labelledby="about-title">
    <div class="wrap hero-top">
      <div class="hero-heading">
        <h1 id="about-title">{u['name']} <span lang="{u['lang_code']}">{u['other']}</span></h1>
        <p class="affiliation">{d['affiliation_html']}</p>
      </div>
      <img class="portrait" src="images/previews/portrait-640.jpg" srcset="images/previews/portrait-320.jpg 320w, images/previews/portrait-640.jpg 640w" sizes="(max-width: 640px) 27vw, 232px" alt="{'Illustrated graduation portrait of Junjie Hu' if lang == 'en' else '胡俊杰身着学位服的插画肖像'}" width="640" height="800" fetchpriority="high">
      <div class="hero-body">
        <p class="biography">{d['bio_html']}</p>
        <div class="hero-links">
          <div class="hero-actions">
            <a class="button primary" href="#publications">{u['browse_papers']}</a>
            <a class="button" href="JunjieHu_CV.pdf" target="_blank" rel="noopener">{icon('file')}{u['cv']}</a>
          </div>
          <div class="social-links">
            <a href="{escape(SCHOLAR)}" target="_blank" rel="noopener">{icon('scholar')}{u['scholar']}</a>
            <a href="https://github.com/junjiehu-traffic" target="_blank" rel="noopener">{icon('github')}GitHub</a>
            <a href="mailto:junjiehuits@gmail.com">{icon('mail')}{u['email']}</a>
            <a href="wechat.jpg" class="wechat-link">{icon('chat')}{u['wechat']}</a>
          </div>
        </div>
      </div>
    </div>
    <figure id="wave" class="wave enhanced">
      <div class="wave-plot" role="img" aria-label="{u['wave_label']}"><canvas class="wave-base"></canvas><canvas class="wave-over"></canvas><span class="wave-axis y">{u['wave_y']}</span><span class="wave-axis x">{u['wave_x']}</span><span class="wave-readout" hidden></span></div>
      <figcaption class="wrap wave-bar">
        <p class="wave-text">{u['wave_text']}</p>
        <div class="wave-modes" role="group" aria-label="{u['project_items'][0]['title']}"><button type="button" data-wave="none" aria-pressed="true">{u['wave_modes'][0]}</button><button type="button" data-wave="ease" aria-pressed="false">{u['wave_modes'][1]}</button></div>
        <p class="wave-result" role="status"><b></b>{u['wave_result']}</p>
      </figcaption>
    </figure>
  </section>
  <section id="research" aria-labelledby="heading-research">{heading('research',u)}
    <div class="research-grid">{''.join(areas)}</div>
  </section>
  <section id="publications" aria-labelledby="heading-publications">
    {heading('publications',u,f'<span class="section-count">{count}</span>')}
    <div class="catalogue-layout">
      <div class="catalogue-aside">
        <div class="publication-tools enhanced">
          <label class="search-label" for="publication-search">{u['search']}</label>
          <div class="search-row"><div class="search-field">{icon('search')}<input id="publication-search" type="search" placeholder="{u['placeholder']}" autocomplete="off"></div>
          <label class="year-field"><span class="sr-only">{u['year']}</span><select id="year-filter"><option value="all">{u['all_years']}</option>{years}</select></label></div>
          <div class="topic-filters" role="group" aria-label="{u['research_contents']}">{filters}</div>
          <div class="results-row"><p id="result-count" role="status" aria-live="polite">{u['result'].format(count=count)}</p><button id="reset-filters" type="button" hidden>{u['reset']}</button></div>
        </div>
        <p class="publication-note">{u['order_note']}<br>{u['note']}</p>
      </div>
      <div class="catalogue-results"><div class="publications-list">{pubs}</div><p id="empty-results" hidden>{u['empty']}</p></div>
    </div>
  </section>
  <section id="news" class="archive-section" aria-labelledby="heading-news">{heading('news',u)}
    <ol class="news-list"><li><time datetime="2026-10">2026.10</time><p>{u['news_honor']}</p></li><li><time datetime="2026">2026</time><p>{u['news_phd']}</p></li><li><time datetime="2026">2026</time><p>{u['news_grad']}</p></li></ol>
  </section>
  <section id="experience" class="archive-section" aria-labelledby="heading-experience">{heading('experience',u)}<div class="experience-list">{d['experience_html']}</div></section>
  <section id="honors" class="archive-section" aria-labelledby="heading-honors">{heading('honors',u)}<div class="honors-grid">{honors}</div></section>
  <section id="projects" aria-labelledby="heading-projects">{heading('projects',u)}
    {projects}
  </section>
  <section class="contact-section" aria-labelledby="contact-title"><div><h2 id="contact-title">{u['contact']}</h2><p>{u['contact_text']}</p></div><a href="mailto:junjiehuits@gmail.com">junjiehuits@gmail.com</a></section>
</main>
<footer><div><p>© {UPDATED.year} {u['name']}<span>{u['footer']}</span></p><p>{u['updated']} <time datetime="{DATA['updated']}">{u['date']}</time> · <a href="https://github.com/Anleeno/anleeno-academic" target="_blank" rel="noopener">{u['inspired']}</a></p></div></footer>
<dialog id="paper-dialog" aria-label="{u['preview']}"><div class="dialog-top"><span>{u['preview']}</span><button class="icon-button dialog-close" aria-label="{u['close']}">{icon('close')}</button></div><div class="dialog-body"></div></dialog>
<dialog id="wechat-dialog" aria-labelledby="wechat-title"><div class="dialog-top"><h2 id="wechat-title">{u['wechat_title']}</h2><button class="icon-button dialog-close" aria-label="{u['close']}">{icon('close')}</button></div><div class="wechat-body"><img src="wechat.jpg" alt="{u['wechat_title']}" width="400" height="400" loading="lazy"><p>{u['wechat_hint']}</p></div></dialog>
<div id="toast" role="status" aria-live="polite"></div><button class="back-to-top icon-button enhanced" type="button" aria-label="{u['top']}" hidden>{icon('arrow')}</button>
</body></html>
'''
    with (ROOT / 'frontend' / filename).open('w', encoding='utf-8', newline='\n') as output:
        output.write(re.sub(r'(?m)^[ \t]+$', '', page))
    print(f'Built {filename}: {len(d["publications"])} publications; updated {DATA["updated"]}')


def validate_catalogue():
    fields = ('id', 'doi', 'title', 'authors', 'full_authors', 'corresponding',
              'journal', 'year', 'volume', 'issue', 'page', 'topic', 'sort_date', 'url')

    def records(lang):
        papers = DATA['languages'][lang]['publications']
        result = {p['doi']: tuple(p.get(key) for key in fields) for p in papers}
        if len(papers) != len(result) or len({p['id'] for p in papers}) != len(papers):
            raise ValueError(f'Duplicate DOI or publication ID in {lang}')
        if any(p['url'] != 'https://doi.org/' + p['doi'] for p in papers):
            raise ValueError(f'Incorrect DOI link in {lang}')
        return result

    catalogue = records('en')
    if catalogue != records('zh') or DATA['pdf_links'].keys() - catalogue.keys():
        raise ValueError('Inconsistent bilingual publication data or PDF links')

    for doi, link in DATA['pdf_links'].items():
        if not link['url'].startswith('https://') or link['type'] not in UI['en']['external']:
            raise ValueError(f'Invalid external PDF link for {doi}')


def validate_files():
    frontend = ROOT / 'frontend'
    for name in ASSETS:
        if not (frontend / name).is_file():
            raise FileNotFoundError(f'Missing site asset: {name}')
    for path in frontend.rglob('*'):
        if path.suffix.lower() == '.pdf' and path != frontend / 'JunjieHu_CV.pdf':
            raise ValueError(f'Unexpected PDF in the public site: {path.name}')


if __name__ == '__main__':
    validate_catalogue()
    validate_files()
    build('en')
    build('zh')
