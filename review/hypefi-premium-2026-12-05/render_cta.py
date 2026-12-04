"""계정 공통 CTA 카드. 기존 render_account의 Chrome 캡처와 JPEG 변환 사용."""
import html
import argparse
from pathlib import Path
from render_account import ACCOUNT_THEMES, capture, to_jpeg

OUT = Path(__file__).resolve().parents[1] / 'cta'
CARDS = [
    ('hypefi', '@hypefi_seoul', '프리미엄 경험을\n합리적으로', '프리미엄 경험을 합리적으로 이용하는 방법을 정리합니다.', '팔로우하고 다음 이용 팁을 확인하세요.', '다시 볼 정보는 저장해 두세요.', '#141414', '#F5F3EE', '#C8A55A', "'Apple SD Gothic Neo',sans-serif"),
    ('lovejoyroom', '@lovejoyroom', '작은 공간에\n필요한 기준', '좁은 집의 수납·정리·스마트홈 정보를 전합니다.', '팔로우하고 작은 집 아이디어를 만나보세요.', '다시 쓸 팁은 저장해 두세요.', None, None, None, None),
    ('percentandproof', '@percentandproof', 'Read the label.\nKnow what to check.', 'K-beauty ingredients, labels and evidence explained.', 'Follow for more ingredient guides.', 'Save the details for your next label check.', None, None, None, None),
    ('dayweek', '@dayweek.systems', 'Build a workflow\nyou can reuse.', 'Practical AI prompts and Notion workflows.', 'Follow for more workflows.', 'Save the steps for your next work session.', None, None, None, None),
    ('theborderline', '@theborderline.daily', 'See the context.\nWatch what follows.', 'Global affairs and macroeconomics, with sources.', 'Follow for more context.', 'Save the sources and dates to revisit.', None, None, None, None),
    ('thebetteredge', '@thebetteredge.co', 'Small habits.\nPractical steps.', 'Evidence-informed ideas for everyday habits.', 'Follow for more habit guides.', 'Save an idea to try in your own routine.', None, None, None, None),
    ('tomorrowfit', '@tomorrowfit.daily', '내일 날씨에 맞춰\n입는 아이디어', '내일 예보와 실제 판매 제품으로 착장을 제안합니다.', '팔로우하고 내일의 착장을 만나보세요.', '다시 볼 조합은 저장해 두세요.', '#EEEAE3', '#1B1B1A', '#964628', "'Apple SD Gothic Neo',sans-serif"),
    ('tomorrowlook', '@tomorrow_look_daily_seoul', '내일 날씨에 맞춰\n입는 아이디어', '내일 예보와 실제 판매 제품으로 착장을 제안합니다.', '팔로우하고 내일의 착장을 만나보세요.', '다시 볼 조합은 저장해 두세요.', '#EEEAE3', '#1B1B1A', '#964628', "'Apple SD Gothic Neo',sans-serif"),
]

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--only");args=parser.parse_args()
    OUT.mkdir(exist_ok=True)
    rows = ['# 계정별 공통 팔로우 유도 카드', '', '작성일 2026-12-04, 버전 1.0', '크기 1080x1350.', '제작 도구 render/tools/render_cta.py.', '이미지 생성 없이 기존 Chrome 렌더 함수를 사용했습니다.', '', '| 키 | 핸들 | 제목 | 제공 정보 | 팔로우 문구 | 저장 문구 |', '|---|---|---|---|---|---|']
    for key, handle, title, value, follow, save, bg, ink, accent, font in CARDS:
        if args.only and key != args.only: continue
        if bg is None:
            theme = ACCOUNT_THEMES[key]
            pal = theme['tones']['a']
            bg, ink, accent, font = pal['bg'], pal['ink'], pal['acc'], theme['fonts']['fh']
        esc = html.escape
        body = f'''<!doctype html><html lang="{'ko' if key in ('hypefi','lovejoyroom','tomorrowfit') else 'en'}"><meta charset="utf-8"><title>OK</title><style>
        *{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;background:{bg};color:{ink};font-family:{font};padding:110px 96px;overflow:hidden}}
        header{{font-size:30px;padding-bottom:34px;border-bottom:2px solid {accent}}}h1{{font-size:66px;line-height:1.23;margin-top:124px;letter-spacing:-1.5px;font-weight:700}}.value{{font-size:30px;line-height:1.6;margin-top:58px;white-space:nowrap;letter-spacing:-.8px}}
        .cta{{margin-top:126px;border-top:4px solid {accent};padding-top:42px;font-size:33px;line-height:1.7}}footer{{position:absolute;left:96px;bottom:118px;font-size:24px;letter-spacing:2px;color:{accent}}}</style>
        <header>{esc(handle)}</header><h1>{esc(title).replace(chr(10), '<br>')}</h1><p class="value">{esc(value)}</p><div class="cta"><p>{esc(follow)}</p><p>{esc(save)}</p></div><footer>FOLLOW / SAVE</footer>
        <script>onload=()=>{{let bad=[...document.querySelectorAll('header,h1,.value,.cta,footer')].filter(e=>{{let r=e.getBoundingClientRect();return r.left<96||r.right>984||r.bottom>1232||e.scrollWidth>e.clientWidth+1}});document.title=bad.length?'OVERFLOW':'OK'}}</script></html>'''
        path = OUT / f'{key}.html'
        if key == 'hypefi':
            body = body.replace('background:#141414;', "background:linear-gradient(rgba(10,11,10,.76),rgba(10,11,10,.86)),url('seoul-night.jpg') center/cover;")
        path.write_text(body)
        if key == 'hypefi':
            from safe_area import render_hypefi_cta
            render_hypefi_cta()
            print(key, 'OK (Pillow)', flush=True)
            continue
        result = capture(path, OUT / f'{key}.png')
        if result != 'OK':
            raise RuntimeError(f'{key}: {result}')
        to_jpeg(OUT / f'{key}.png', OUT / f'{key}.jpg')
        (OUT / f'{key}.png').unlink()
        rows.append('| ' + ' | '.join([key, handle, title.replace('\n', '<br>'), value, follow, save]) + ' |')
        print(key, result, flush=True)
    if args.only: return
    (OUT / 'README.md').write_text('\n'.join(rows) + '\n')

if __name__ == '__main__':
    main()
