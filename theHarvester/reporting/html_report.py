from __future__ import annotations

import html
from dataclasses import dataclass, field
from datetime import datetime
from typing import Sequence


@dataclass
class ReportData:
    domain: str = ''
    emails: Sequence[str] = field(default_factory=list)
    hosts: Sequence[str] = field(default_factory=list)
    ips: Sequence[str] = field(default_factory=list)
    urls: Sequence[str] = field(default_factory=list)
    interesting_urls: Sequence[str] = field(default_factory=list)
    linkedin_people: Sequence[str] = field(default_factory=list)
    linkedin_links: Sequence[str] = field(default_factory=list)
    twitter_people: Sequence[str] = field(default_factory=list)
    people: Sequence[dict] = field(default_factory=list)
    asns: Sequence[str] = field(default_factory=list)
    takeover_results: dict = field(default_factory=dict)
    shodan_results: Sequence = field(default_factory=list)
    screenshots: Sequence[tuple[str, str]] = field(default_factory=list)
    sources: Sequence[str] = field(default_factory=list)


class HTMLReport:
    CSS = '''
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Oxygen,Ubuntu,sans-serif;background:#0d1117;color:#c9d1d9;line-height:1.5;padding:20px}
.container{max-width:1400px;margin:0 auto}
h1{color:#58a6ff;font-size:28px;margin-bottom:4px}
.subtitle{color:#8b949e;font-size:14px;margin-bottom:24px}
.summary{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin-bottom:28px}
.card{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:16px;text-align:center}
.card .count{font-size:28px;font-weight:700;color:#58a6ff}
.card .label{font-size:12px;color:#8b949e;margin-top:4px;text-transform:uppercase;letter-spacing:.5px}
.tabs{display:flex;flex-wrap:wrap;gap:2px;margin-bottom:0;border-bottom:1px solid #30363d}
.tab{background:0 0;border:none;color:#8b949e;padding:10px 18px;cursor:pointer;font-size:14px;border-bottom:2px solid transparent;transition:all .15s}
.tab:hover{color:#c9d1d9;background:#161b22}
.tab.active{color:#58a6ff;border-bottom-color:#58a6ff;font-weight:600}
.panel{display:none;background:#161b22;border:1px solid #30363d;border-top:none;border-radius:0 0 8px 8px;padding:20px}
.panel.active{display:block}
table{width:100%;border-collapse:collapse;font-size:13px}
th{background:#0d1117;color:#8b949e;font-weight:600;text-align:left;padding:10px 12px;border-bottom:2px solid #30363d;cursor:pointer;user-select:none;white-space:nowrap}
th:hover{color:#c9d1d9}
th .arrow{color:#58a6ff;margin-left:4px;font-size:11px}
td{padding:8px 12px;border-bottom:1px solid #21262d;color:#c9d1d9;word-break:break-all}
tr:hover td{background:#1c2128}
.badge{display:inline-block;padding:2px 8px;border-radius:12px;font-size:11px;font-weight:600}
.badge-email{background:#1a3a4a;color:#58a6ff}
.badge-host{background:#1a3a2a;color:#3fb950}
.badge-ip{background:#3a1a2a;color:#f85149}
.badge-url{background:#3a2a1a;color:#d29922}
.badge-info{background:#1a1a3a;color:#a5a5ff}
.empty{color:#8b949e;font-style:italic;padding:20px;text-align:center}
.search-box{margin-bottom:16px}
.search-box input{width:100%;padding:8px 12px;background:#0d1117;border:1px solid #30363d;border-radius:6px;color:#c9d1d9;font-size:14px;outline:0}
.search-box input:focus{border-color:#58a6ff}
.panel-count{float:right;color:#8b949e;font-size:12px;margin-top:2px}
.screenshot-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}
.screenshot-card{background:#0d1117;border:1px solid #30363d;border-radius:8px;overflow:hidden}
.screenshot-card img{width:100%;display:block;border-bottom:1px solid #30363d}
.screenshot-card .caption{padding:8px 12px;font-size:12px;color:#8b949e;word-break:break-all}
footer{margin-top:40px;padding-top:16px;border-top:1px solid #30363d;color:#8b949e;font-size:12px;text-align:center}
'''

    JS = '''
function switchTab(tab,panelId){document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));document.querySelectorAll('.panel').forEach(p=>p.classList.remove('active'));tab.classList.add('active');document.getElementById(panelId).classList.add('active')}
function filterTable(inputId,tableId){const q=inputId?document.getElementById(inputId).value.toLowerCase():'';const rows=document.getElementById(tableId).querySelectorAll('tbody tr');rows.forEach(r=>{const match=q===''||r.textContent.toLowerCase().includes(q);r.style.display=match?'':'none'});}
function sortTable(tableId,col){const t=document.getElementById(tableId);const tb=t.querySelector('tbody');const rows=Array.from(tb.querySelectorAll('tr'));const dir=t.querySelectorAll('th')[col].classList.toggle('asc')?-1:1;rows.sort((a,b)=>{const av=(a.children[col]?.textContent||'').trim();const bv=(b.children[col]?.textContent||'').trim();const an=parseFloat(av);const bn=parseFloat(bv);if(!isNaN(an)&&!isNaN(bn))return(an-bn)*dir;return av.localeCompare(bv)*dir});rows.forEach(r=>tb.appendChild(r))}
'''

    @staticmethod
    def _escape(text: str) -> str:
        return html.escape(str(text))

    @staticmethod
    def _build_summary_cards(data: ReportData) -> str:
        items = [
            ('Emails', len(data.emails), 'badge-email'),
            ('Subdomains', len(data.hosts), 'badge-host'),
            ('IPs', len(data.ips), 'badge-ip'),
            ('URLs', len(data.urls), 'badge-url'),
            ('Interesting URLs', len(data.interesting_urls), 'badge-info'),
            ('ASNs', len(data.asns), 'badge-info'),
            ('Sources', len(data.sources), 'badge-info'),
        ]
        cards = ''
        for label, count, _ in items:
            cards += f'<div class="card"><div class="count">{count}</div><div class="label">{label}</div></div>'
        return cards

    @staticmethod
    def _build_section_tab(name: str, panel_id: str, items: Sequence, badge_class: str, columns: Sequence[str], row_fn) -> str:
        if not items:
            return ''
        tab_id = f'tab-{panel_id}'
        tabs = f'<button class="tab active" onclick="switchTab(this,\'{panel_id}\')" id="{tab_id}">{name} <span class="badge {badge_class}">{len(items)}</span></button>'
        rows = ''.join(row_fn(item) for item in items)
        table_id = f'table-{panel_id}'
        headers = ''.join(f'<th onclick="sortTable(\'{table_id}\',{i})">{col} <span class="arrow">&#9650;</span></th>' for i, col in enumerate(columns))

        panel = f'''<div class="panel active" id="{panel_id}">
<div class="search-box"><input id="search-{panel_id}" placeholder="Filter {name.lower()}..." oninput="filterTable(\'search-{panel_id}\',\'{table_id}\')"></div>
<table id="{table_id}"><thead><tr>{headers}</tr></thead><tbody>{rows}</tbody></table>
</div>'''
        return tabs + panel

    @staticmethod
    def _build_screenshot_section(screenshots: Sequence[tuple[str, str]]) -> str:
        if not screenshots:
            return ''
        tabs = f'<button class="tab" onclick="switchTab(this,\'panel-screenshots\')">Screenshots <span class="badge badge-info">{len(screenshots)}</span></button>'
        grid = ''
        for url, path in screenshots:
            grid += f'<div class="screenshot-card"><img src="{HTMLReport._escape(path)}" alt="{HTMLReport._escape(url)}"><div class="caption">{HTMLReport._escape(url)}</div></div>'
        panel = f'''<div class="panel" id="panel-screenshots">
<div class="screenshot-grid">{grid}</div>
</div>'''
        return tabs + panel

    @staticmethod
    def _build_takeover_section(results: dict) -> str:
        if not results:
            return ''
        tabs = f'<button class="tab" onclick="switchTab(this,\'panel-takeover\')">Takeover <span class="badge badge-ip">{len(results)}</span></button>'
        rows = ''
        for host, vuln in results.items():
            status = '&#10060; Vulnerable' if vuln else '&#10004; Safe'
            rows += f'<tr><td>{HTMLReport._escape(host)}</td><td>{status}</td></tr>'
        panel = f'''<div class="panel" id="panel-takeover">
<table id="table-takeover"><thead><tr><th onclick="sortTable(\'table-takeover\',0)">Host <span class="arrow">&#9650;</span></th><th onclick="sortTable(\'table-takeover\',1)">Status <span class="arrow">&#9650;</span></th></tr></thead><tbody>{rows}</tbody></table>
</div>'''
        return tabs + panel

    @staticmethod
    def _build_shodan_section(results: Sequence) -> str:
        if not results:
            return ''
        tabs = f'<button class="tab" onclick="switchTab(this,\'panel-shodan\')">Shodan <span class="badge badge-ip">{len(results)}</span></button>'
        rows = ''
        for row in results:
            cells = ''.join(f'<td>{HTMLReport._escape(str(c))}</td>' for c in row)
            rows += f'<tr>{cells}</tr>'
        panel = f'''<div class="panel" id="panel-shodan">
<table id="table-shodan"><thead><tr><th onclick="sortTable(\'table-shodan\',0)"># <span class="arrow">&#9650;</span></th></tr></thead><tbody>{rows}</tbody></table>
</div>'''
        return tabs + panel

    @staticmethod
    def _build_sources_section(sources: Sequence[str]) -> str:
        if not sources:
            return ''
        tabs = f'<button class="tab" onclick="switchTab(this,\'panel-sources\')">Sources <span class="badge badge-info">{len(sources)}</span></button>'
        items = ''.join(f'<span class="badge badge-info" style="margin:3px;font-size:13px;padding:4px 12px">{HTMLReport._escape(s)}</span> ' for s in sources)
        panel = f'''<div class="panel" id="panel-sources"><div style="line-height:2">{items}</div></div>'''
        return tabs + panel

    @classmethod
    def generate(cls, data: ReportData) -> str:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        tab_bar = ''
        panels_content = ''

        def add_section(name: str, panel_id: str, items: Sequence, badge_class: str, columns: Sequence[str], row_fn) -> None:
            nonlocal tab_bar, panels_content
            result = cls._build_section_tab(name, panel_id, items, badge_class, columns, row_fn)
            if result:
                tab_bar += result.split('</div>')[0] + '</div>'
                panels_content += result.split('</div>', 1)[1] if '</div>' in result else ''

        tab_bar = '<div class="tabs" id="tab-bar">'
        panels_content = ''

        sections_tabs = []
        sections_panels = []

        def make_tab(name, panel_id, items, badge_class, columns, row_fn):
            if not items:
                return
            tabs_html = f'<button class="tab" onclick="switchTab(this,\'{panel_id}\')">{name} <span class="badge {badge_class}">{len(items)}</span></button>'
            headers = ''.join(f'<th onclick="sortTable(\'{panel_id}\',{i})">{col} <span class="arrow">&#9650;</span></th>' for i, col in enumerate(columns))
            rows = ''.join(row_fn(item) for item in items)
            panel_html = f'''<div class="panel" id="{panel_id}">
<div class="search-box"><input id="search-{panel_id}" placeholder="Filter {name.lower()}..." oninput="filterTable('search-{panel_id}','{panel_id}')"></div>
<table id="{panel_id}"><thead><tr>{headers}</tr></thead><tbody>{rows}</tbody></table>
</div>'''
            sections_tabs.append(tabs_html)
            sections_panels.append(panel_html)

        make_tab('Emails', 'panel-emails', data.emails, 'badge-email', ['Email'],
                  lambda e: f'<tr><td>{cls._escape(e)}</td></tr>')

        make_tab('Subdomains', 'panel-hosts', data.hosts, 'badge-host', ['Host'],
                  lambda h: f'<tr><td>{cls._escape(h)}</td></tr>')

        make_tab('IPs', 'panel-ips', data.ips, 'badge-ip', ['IP Address'],
                  lambda ip: f'<tr><td>{cls._escape(ip)}</td></tr>')

        make_tab('URLs', 'panel-urls', data.urls, 'badge-url', ['URL'],
                  lambda u: f'<tr><td><a href="{cls._escape(u)}" target="_blank" style="color:#58a6ff">{cls._escape(u)}</a></td></tr>')

        make_tab('Interesting URLs', 'panel-iurls', data.interesting_urls, 'badge-info', ['URL'],
                  lambda u: f'<tr><td><a href="{cls._escape(u)}" target="_blank" style="color:#58a6ff">{cls._escape(u)}</a></td></tr>')

        make_tab('ASNs', 'panel-asns', data.asns, 'badge-info', ['ASN'],
                  lambda a: f'<tr><td>{cls._escape(a)}</td></tr>')

        if data.linkedin_people:
            sections_tabs.append(f'<button class="tab" onclick="switchTab(this,\'panel-linkedin-people\')">LinkedIn People <span class="badge badge-info">{len(data.linkedin_people)}</span></button>')
            rows_ = ''.join(f'<tr><td>{cls._escape(p)}</td></tr>' for p in data.linkedin_people)
            sections_panels.append(f'<div class="panel" id="panel-linkedin-people"><table><thead><tr><th>Profile</th></tr></thead><tbody>{rows_}</tbody></table></div>')

        if data.linkedin_links:
            sections_tabs.append(f'<button class="tab" onclick="switchTab(this,\'panel-linkedin-links\')">LinkedIn Links <span class="badge badge-info">{len(data.linkedin_links)}</span></button>')
            rows_ = ''.join(f'<tr><td><a href="{cls._escape(l)}" target="_blank" style="color:#58a6ff">{cls._escape(l)}</a></td></tr>' for l in data.linkedin_links)
            sections_panels.append(f'<div class="panel" id="panel-linkedin-links"><table><thead><tr><th>URL</th></tr></thead><tbody>{rows_}</tbody></table></div>')

        if data.twitter_people:
            sections_tabs.append(f'<button class="tab" onclick="switchTab(this,\'panel-twitter\')">Twitter <span class="badge badge-info">{len(data.twitter_people)}</span></button>')
            rows_ = ''.join(f'<tr><td>{cls._escape(u)}</td></tr>' for u in data.twitter_people)
            sections_panels.append(f'<div class="panel" id="panel-twitter"><table><thead><tr><th>User</th></tr></thead><tbody>{rows_}</tbody></table></div>')

        if data.people:
            sections_tabs.append(f'<button class="tab" onclick="switchTab(this,\'panel-people\')">People <span class="badge badge-info">{len(data.people)}</span></button>')
            rows_ = ''
            for p in data.people:
                if isinstance(p, dict):
                    cells = ''.join(f'<td>{cls._escape(str(v))}</td>' for v in p.values())
                    rows_ += f'<tr>{cells}</tr>'
                else:
                    rows_ += f'<tr><td>{cls._escape(str(p))}</td></tr>'
            sections_panels.append(f'<div class="panel" id="panel-people"><table><thead><tr><th>Details</th></tr></thead><tbody>{rows_}</tbody></table></div>')

        takeover_html = cls._build_takeover_section(data.takeover_results)
        shodan_html = cls._build_shodan_section(data.shodan_results)
        screenshot_html = cls._build_screenshot_section(data.screenshots)
        sources_html = cls._build_sources_section(data.sources)

        for t in takeover_html.split('</div>')[0] + '</div>':
            pass

        all_tabs = sections_tabs + [
            t for t in [takeover_html[:takeover_html.find('</div>') + 6] if takeover_html else '']
        ]
        all_panels = sections_panels + [
            p for p in [takeover_html[takeover_html.find('</div>') + 6:] if takeover_html else '']
        ]

        tab_bar = '<div class="tabs">'
        first = True
        for t in sections_tabs:
            if first:
                t2 = t.replace('class="tab"', 'class="tab active"', 1) if 'active' not in t else t
                first = False
            else:
                t2 = t
            tab_bar += t2 + '\n'

        for part in [takeover_html, shodan_html, screenshot_html, sources_html]:
            if part:
                part_tabs_end = part.find('</div>') + 6
                part_tabs = part[:part_tabs_end]
                part_panel = part[part_tabs_end:]
                if not first:
                    tab_bar += part_tabs + '\n'
                    sections_panels.append(part_panel)
                else:
                    t2 = part_tabs.replace('class="tab"', 'class="tab active"', 1) if 'active' not in part_tabs else part_tabs
                    tab_bar += t2 + '\n'
                    sections_panels.append(part_panel)
                    first = False

        tab_bar += '</div>'

        panels_html = ''
        first_panel = True
        for p in sections_panels:
            if first_panel:
                p2 = p.replace('<div class="panel"', '<div class="panel active"', 1) if 'active' not in p else p
                first_panel = False
            else:
                p2 = p
            panels_html += p2 + '\n'

        summary_cards = cls._build_summary_cards(data)

        return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>theHarvester Report - {cls._escape(data.domain)}</title>
<style>{cls.CSS}</style>
</head>
<body>
<div class="container">
<h1>&#128270; theHarvester Report: {cls._escape(data.domain)}</h1>
<div class="subtitle">Generated {now}</div>
<div class="summary">{summary_cards}</div>
{tab_bar}
{panels_html}
<footer>Generated by theHarvester on {now}</footer>
</div>
<script>{cls.JS}</script>
</body>
</html>'''

    @classmethod
    def generate_to_file(cls, data: ReportData, filepath: str) -> str:
        html_content = cls.generate(data)
        import os
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        return filepath
