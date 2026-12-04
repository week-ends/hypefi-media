"""Build review drafts and copy assets; never post to Instagram."""
from pathlib import Path
import json, shutil, hashlib, io, contextlib, importlib.util
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps, ImageDraw, ImageFont

R = Path(__file__).resolve().parents[2]
MEDIA = R.parent / 'hypefi-media'
NOW = datetime.now(ZoneInfo('Asia/Seoul')).isoformat(timespec='seconds')
SERIF = R/'render/posts/314-남산골한옥마을/assets/NotoSerifKR-Regular.otf'
SANS = '/System/Library/Fonts/AppleSDGothicNeo.ttc'
CTA_ALT = '11/11, 광화문광장 야경 위에 @hypefi_seoul, 프리미엄 경험을 합리적으로, 프리미엄 경험을 합리적으로 이용하는 방법을 정리합니다, 팔로우하고 다음 이용 팁을 확인하세요, 다시 볼 정보는 저장해 두세요라는 공통 안내.'
CTA_CREDIT = '11장 서울관광아카이브(서울관광재단), 공공누리 제1유형, 2024.12.11 광화문광장 야경.\nhttps://commons.wikimedia.org/wiki/File:Nightview_of_the_Gwanghwamun_Square_2024.jpg\nhttp://www.kogl.or.kr/info/licenseType1.do'
AS1 = 'https://flyasiana.com/C/KR/KO/contents/mileage-expiration-dates'
AS2 = 'https://flyasiana.com/C/KR/KO/contents/mileage-tickets'
MA = 'https://www.marriott.com/ko/loyalty/terms/default.mi'
HI = 'https://www.hilton.com/ko/hilton-honors/terms/'
HF = 'https://www.hilton.com/ko/hilton-honors/support-faq/'
DATA = {
319: dict(folder='319-아시아나마일리지연말점검', title='아시아나 마일리지 연말 사용 점검', short='아시아나항공', urls=[AS1, AS2],
 intro='아시아나 마일리지로 비즈니스를 예약하려면 잔액보다 소멸일과 좌석을 먼저 확인하세요.',
 note='304의 마일리지 활용 방향을 잇되, 스카이패스 통합 비율·시행일은 이번 원고에서 다루지 않습니다.',
 cards=[
 ('연말 마일리지 점검','비즈니스 예약 전|소멸일부터 확인', ['12월에는 보유 마일리지 유효기간부터 점검','예약 가능한 마일리지 좌석은 별도 배정'], 'S1·S2 / 확인 순서'),
 ('유효기간 · 적립 당시 등급','10년과 12년,|적립 당시가 기준', ['매직마일즈·실버·골드: 10년째 되는 해의 12월 31일까지','다이아몬드·다이아몬드 플러스·플래티늄: 12년째 되는 해의 12월 31일까지',"‘탑승일’ 또는 ‘적립일’로부터 계산 · 한국 시각 기준"], 'S1'),
 ('기준 날짜 구분','탑승 마일은|탑승일로 계산', ['항공 탑승 마일리지의 기준은 탑승일','그 밖의 일반 마일리지는 적립일 기준','늦게 적립 요청해도 탑승일 기준은 같아요'], 'S1 / 기준일 구분'),
 ('잔액과 좌석 구분','마일이 충분해도|좌석은 따로 확인', ['마일리지 좌석은 일반 항공권과 구분 배정','비즈니스·비즈니스 스마티움 예약 클래스: I','원하는 날짜의 마일리지 좌석부터 조회'], 'S2 / 예약 순서'),
 ('성수기 공제','성수기에는|50% 추가 공제', ['탑승일이 성수기인 경우 평수기보다 마일리지가 50% 추가 공제됩니다.','같은 노선도 탑승일의 성수기 여부 확인'], 'S2'),
 ('현금 부담 확인','마일리지 항공권도|추가 결제가 있어요', ['유류할증료·제세공과금·제반 수수료는 회원 부담','현금 항공권과 비교할 때 추가 결제액도 포함'], 'S2 / 총부담 비교'),
 ('구매시한 확인','예약한 뒤에는|구매시한까지 발급', ['예약 시 안내 받은 항공권 구매시한까지 발급','예약만 하고 발급을 미루지 않도록 알림 설정'], 'S2 / 편집 점검'),
 ('사용 순서','짧게 남은 마일부터|먼저 공제', ['유효기간 적용 마일리지가 먼저 사용돼요','그 안에서는 잔여 유효기간이 짧은 순서','유효기간 없는 과거 적립분과 구분'], 'S1 / 공제 순서'),
 ('취소 전 확인','취소한다고|유효기간이 늘진 않아요', ['환급 마일리지는 발급 때의 유효기간 유지','환불 시 이미 유효기간이 지난 마일리지는 환급 불가','연말 발급 후 취소 계획이라면 특히 확인'], 'S1 / 취소 위험'),
 ('예약 전 체크','소멸일·좌석·현금,|세 가지를 같이', ['소멸 예정 잔액 → I 클래스 좌석 → 추가 현금 순으로 확인','실제 좌석·발권 가능 여부는 예약 단계에서 확인','카드 할인 혜택이 아닌 마일리지 이용 안내'], 'S1·S2 / 자체 체크리스트')],
 tags='#hypefi_seoul #아시아나마일리지 #마일리지 #비즈니스항공권 #연말여행'),
320: dict(folder='320-메리어트포인트5박', title='메리어트 포인트 5박 예약 조건', short='Marriott Bonvoy 약관 3.3.d', urls=[MA],
 intro='메리어트 포인트로 5박을 예약할 때는 예약을 나누기 전에 적용 조건을 확인하세요.',
 note='12월 겨울 연박을 위한 상시 제도 안내이며 12월 한정 할인이나 현금 숙박 할인율을 주장하지 않습니다.',
 cards=[
 ('겨울 연박 · 메리어트 본보이','포인트 5박,|예약은 하나로', ['4박 요금으로 5박 투숙 혜택','스탠다드 사용 리워드 또는 포인트세이버 리워드','하나의 예약으로 포인트 5박 연속 숙박 시 적용'], 'S1 3.3.d'),
 ('예약 단위','확인 번호 1개로|연속 5박 예약', ['여러 예약으로 나눈 연속 숙박은 적용 불가','겨울 휴가 일정이 정해지면 5박을 한 번에 조회'], 'S1 3.3.d / 예약 방식'),
 ('무료 숙박일','마지막 날보다|가장 적은 포인트 날', ['무료 혜택은 포인트 사용 금액이 가장 낮은 숙박일에 적용','최저 포인트 날짜가 같으면 그중 첫 번째 날'], 'S1 3.3.d / 계산 기준'),
 ('객실 유형','스탠다드 객실|표시부터 확인', ['이 혜택은 스탠다드 객실에만 적용','프리미엄 객실은 해당되지 않음','사진은 과거 호텔 자료이며 객실 유형을 보증하지 않음'], 'S1 3.3.d / 객실 구분'),
 ('현금 혼합 제외','현금 + 포인트는|적용되지 않아요', ['현금 + 포인트 리워드에는 5박 혜택 미적용','전액 포인트 조건과 별개 요금인지 확인'], 'S1 3.3.d / 결제 비교'),
 ('숙박권과 구분','무료 숙박 어워드도|같이 쓰기 전 확인', ['무료 숙박 어워드를 사용한 투숙에는 적용 불가','숙박권과 포인트 중 어떤 예약인지 먼저 구분'], 'S1 3.3.d / 리워드 비교'),
 ('예약 시점','체크인한 뒤에는|혜택 적용 불가', ['호텔 체크인 완료 후에는 5박 혜택 적용 불가','예약 완료 전에 전체 포인트 차감 내역 확인'], 'S1 3.3.d / 확인 시점'),
 ('일정 변경','날짜를 바꾸면|포인트도 다시 확인', ['예약 수정으로 필요한 포인트가 달라지면 회원 부담','변경 전과 변경 후의 총 포인트를 비교'], 'S1 3.3.d / 변경 비교'),
 ('미사용분','못 쓴 혜택은|포인트로 돌려주지 않아요', ['혜택 미사용분은 포인트 환불 불가','무료 숙박 크레딧으로도 제공되지 않음','필요한 숙박일수에 맞춰 예약'], 'S1 3.3.d / 일정 점검'),
 ('겨울 예약 체크','예약 1개·5박·객실,|세 조건부터', ['스탠다드 사용 또는 포인트세이버로 연속 5박','무료 숙박 어워드·현금 + 포인트 제외','대상 카드 없이 회원 포인트로 이용하는 제도'], 'S1 3.3.d / 자체 체크리스트')],
 tags='#hypefi_seoul #메리어트본보이 #호텔포인트 #포인트숙박 #겨울여행'),
321: dict(folder='321-힐튼포인트5박', title='힐튼 엘리트 포인트 5박 예약 조건', short='Hilton Honors 약관·FAQ', urls=[HI, HF],
 intro='힐튼 포인트로 5박째 무료 혜택을 받으려면 보유 등급과 객실 리워드부터 확인하세요.',
 note='메리어트와 달리 엘리트 등급이 필요하며, 무료로 처리되는 숙박일과 예약 조건을 힐튼 공식 문구로 구분했습니다.',
 cards=[
 ('겨울 연박 · 힐튼 Honors','포인트 5박 전에|엘리트 등급 확인', ['실버·골드·다이아몬드·다이아몬드 리저브 대상','전액 포인트로 스탠다드 객실 5박 이상 연속 숙박','조건 충족 시 5박째 무료 숙박'], 'S1·S2'),
 ('등급 조건','일반 회원 가입만으로|자동 적용되지 않아요', ['실버·골드·다이아몬드·다이아몬드 리저브 혜택','계정에 로그인해 현재 엘리트 등급 확인'], 'S2 / 가입·등급 구분'),
 ('같은 객실·시설','같은 시설에서|스탠다드 객실 연속 숙박', ['포인트만 사용한 동일한 스탠다드 객실 리워드','예약 시 적용 여부가 확인돼야 해요','현재 객실 상황에 따라 이용 가능 여부 변경'], 'S1 / 예약 조건'),
 ('현금 혼합 제외','포인트 & 머니는|5박 혜택에서 제외', ['유료 숙박과 포인트 & 머니 리워드는 적용 불가','전액 포인트 스탠다드 객실 리워드인지 확인'], 'S1 / 결제 구분'),
 ('패키지와 구분','다른 상품에 묶인|숙박은 따로 확인', ['힐튼·파트너의 상품·패키지·프로모션 일부로 예약하면 미적용','패키지 포함 혜택과 포인트 예약을 각각 비교'], 'S1·S2 / 예약 비교'),
 ('무료 적용일','5·10·15·20일째,|포인트 청구 제외', ['20박 연속 투숙 시 최대 4박 무료','무료가 아닌 날은 해당 스탠다드 리워드 가격 청구','예약 확인서의 전체 차감 포인트 확인'], 'S1'),
 ('예약 경로','공식 사이트·앱에서|로그인 후 조회', ['HiltonHonors.com·힐튼 Honors 앱에서 예약','힐튼 예약 및 고객 관리 센터의 채팅·전화도 가능'], 'S2 / 예약 경로'),
 ('취소·일정 단축','5박 미만으로 줄이면|혜택도 취소', ['연속 숙박을 5박 미만으로 변경하면 혜택 취소','무료 숙박 없이 전체 리워드 가격을 다시 산정'], 'S2 / 변경 결과'),
 ('조기 체크아웃','다섯째 밤 전에 나가면|무료 숙박 취소', ['5박째 숙박일 이전 체크아웃 시 무료 숙박 취소','혜택은 현금 또는 포인트로 제공되지 않음'], 'S1 / 조기 퇴실'),
 ('겨울 예약 체크','등급·전액 포인트·연박,|세 조건을 같이', ['엘리트 등급으로 동일 스탠다드 객실 5박 이상','공식 예약에서 적용 내역과 변경 조건 확인','특정 신용카드 없이 보유 등급·포인트 기준으로 설명'], 'S1·S2 / 자체 체크리스트')],
 tags='#hypefi_seoul #힐튼아너스 #호텔포인트 #포인트숙박 #겨울여행')}

def font(size, serif=False):
    return ImageFont.truetype(str(SERIF) if serif else SANS, size)

def wrap(text, f, width=864):
    lines=[]; line=''
    for word in text.split():
        nxt=(line+' '+word).strip()
        if f.getlength(nxt)>width and line:
            lines.append(line); line=word
        else: line=nxt
    if line: lines.append(line)
    return lines

def background(path):
    return ImageOps.fit(Image.open(path).convert('RGB'), (1080,1350), method=Image.Resampling.LANCZOS, centering=(.5,.35))

def cta():
    im=background(R/'render/cta/seoul-night.jpg').convert('RGBA')
    im=Image.alpha_composite(im, Image.new('RGBA',im.size,(10,11,10,205))).convert('RGB')
    d=ImageDraw.Draw(im)
    for text,size,y in [('@hypefi_seoul',30,112),('프리미엄 경험을',66,335),('합리적으로',66,425),('프리미엄 경험을 합리적으로 이용하는 방법을 정리합니다.',30,575),('팔로우하고 다음 이용 팁을 확인하세요.',33,830),('다시 볼 정보는 저장해 두세요.',33,890),('FOLLOW / SAVE',24,1210)]:
        f=font(size); assert f.getlength(text)<=888,(text,f.getlength(text))
        d.text((96,y),text,font=f,fill='#F5F3EE',anchor='lt')
    d.line((96,178,984,178),fill='#C8A55A',width=2)
    d.line((96,775,984,775),fill='#C8A55A',width=4)
    im.save(R/'render/cta/hypefi.jpg',quality=95,subsampling=0)

def build(n):
    a=DATA[n];p=R/'render/posts'/a['folder'];m=json.loads((p/'photos/manifest.json').read_text())
    assert len(m)==10 and len({x['sha256'] for x in m})==10
    alts=[];layouts=[]
    for i,(lead,head,lines,source) in enumerate(a['cards'],1):
        photo=m[i-1];im=background(p/'photos'/f'{i:02d}.jpg').convert('RGBA')
        g=Image.new('RGBA',(1,1350));g.putdata([(10,11,10,int(15+225*max(0,min(1,(y-300)/720)))) for y in range(1350)])
        im=Image.alpha_composite(im,g.resize(im.size)).convert('RGB');d=ImageDraw.Draw(im);boxes=[]
        body=[wrap(s,font(32)) for s in lines];heads=head.split('|')
        height=42+len(heads)*85+25+sum(len(x)*43+13 for x in body)
        y=1140-height;assert y>=460,(n,i,y)
        def put(t,f,color,y,x=108):
            b=d.textbbox((x,y),t,font=f,anchor='lt');assert b[2]<=976 and b[3]<=1320,(n,i,t,b)
            d.text((x,y),t,font=f,fill=color,anchor='lt');boxes.append([t,b])
        put(lead,font(22),'#7EE2AC',y);y+=42
        for t in heads:put(t,font(64,True),'#F7F5EF',y);y+=85
        y+=25
        for block in body:
            for t in block:put(t,font(32),'#DFDCD5',y);y+=43
            y+=13
        put(f'출처 {a["short"]} {source}',font(18),'#B9B6B0',1167)
        condition = {319:'2026.12.05 확인 · 사진은 과거 항공기 자료',320:'예약 1개 · 포인트로 스탠다드 연속 5박 · 2026.12.05 확인',321:'실버 이상 · 전액 포인트 · 동일 스탠다드 연속 5박 · 2026.12.05 확인'}[n]
        put(condition,font(18),'#B9B6B0',1194)
        credit=f'사진 {photo["author"]} / {photo["license"]} / 자르기·문구 추가'
        for j,t in enumerate(wrap(credit,font(16))):put(t,font(16),'#B9B6B0',1221+j*20)
        put('@hypefi_seoul',font(20),'#B9B6B0',1280)
        d.text((972,1280),f'{i:02d} / 11',font=font(20),fill='#B9B6B0',anchor='rt')
        im.save(p/f'{i:02d}.jpg',quality=95,subsampling=0)
        alts.append(f'{i}/11, 과거 자료 사진 {photo["title"]} 위에 {head.replace("|"," ")}라는 제목. '+ ' '.join(lines)+' 정보 기준일 2026년 12월 5일.')
        layouts.append(dict(card=i,boxes=boxes))
    shutil.copy2(R/'render/cta/hypefi.jpg',p/'11.jpg');alts.append(CTA_ALT)
    (p/'alt.json').write_text(json.dumps(alts,ensure_ascii=False,indent=2))
    (p/'cards.json').write_text(json.dumps(a,ensure_ascii=False,indent=2))
    (p/'evidence/layout.json').write_text(json.dumps(layouts,ensure_ascii=False,indent=2))
    caption=a['intro']+'\n'+a['note']+'\n공식 조건은 카드에 함께 적었습니다.\n공식 확인 '+NOW+'\n사진은 과거 자료이며 현재 객실·좌석 재고를 뜻하지 않습니다.\n'
    caption+='사진 1~10: Wikimedia Commons, 자르기·어두운 막·문구 추가.\n'
    groups={}
    for x in m:groups.setdefault((x['author'],x['license'],x['license_url']),[]).append(x['card'])
    for (author,lic,url),nums in groups.items():caption+=','.join(map(str,nums))+f': {author}, {lic}\n{url}\n'
    caption+=''.join(f'{x["card"]} https://commons.wikimedia.org/?curid={x["pageid"]}\n' for x in m)
    caption+='촬영일은 sources.md에 기록.\nCC BY-SA 변형 사진은 해당 동일조건으로 공유합니다.\n'+CTA_CREDIT+'\n광고·제휴 없음\n'+a['tags']+'\n'
    (p/'caption.txt').write_text(caption)
    source='초안 상태: 클로드 검수 전\n\n'+a['title']+'\n공식 확인 시각 '+NOW+'\n'+a['note']+'\n인스타그램 게시·예약·대기열 등록 없음.\n\n공식 출처\n'
    source+='\n'.join(f'S{i} {u}' for i,u in enumerate(a['urls'],1))+'\n'
    source+='공식 본문은 웹 도구로 열어 확인했습니다.\n직접 HTTP 다운로드는 아시아나 timeout, 메리어트·힐튼 403이어서 웹 본문 응답을 별도 보존했습니다.\n근거 보관 research/hypefi-premium-evidence-2026-12-05/web-official-benefits.json\n'
    source+='금액·할인율을 새로 계산한 주장은 없습니다.\n각 기간·대상·제외 조건은 해당 장 본문에 함께 표시했습니다.\n카드 대상 혜택이 아닌 회원 프로그램이며 대상 카드·카드 제외일은 해당 없음.\n12월 한정 혜택으로 표현하지 않았습니다.\n실제 예약 재고·총 현금 부담은 조회하지 않았습니다.\n\n장별 원고와 근거\n'
    for i,(_,h,ls,s) in enumerate(a['cards'],1):source+=f'{i:02d}장 {h.replace("|"," ")}\n'+'\n'.join(ls)+'\n'+s+'\n\n'
    source+='사진 선확보\n원고 작성 전에 서로 다른 사진 10장을 확보하고 접촉 시트로 육안 확인했습니다.\n사진은 과거 항공기·호텔 자료이며 현재 프로그램 참여·객실·좌석을 보증하지 않습니다.\n'
    for x in m:
        source+=f'\n{x["card"]:02d}장 {x["title"]}\n원본 {x["page"]}\n작가 {x["author"]}\n라이선스 {x["license"]} {x["license_url"]}\n촬영일 {x["date"] or "미상"}\n확인 {x["checked"]}\nSHA-256 {x["sha256"]}\n'
    source+='\n변형은 자르기·리사이즈·어두운 막·문구 추가입니다.\nCC BY-SA 사진을 변형한 각 카드는 원본과 같은 라이선스로 제공합니다.\n'+CTA_CREDIT+'\nCTA SHA-256 '+hashlib.sha256((p/'11.jpg').read_bytes()).hexdigest()+'\n'
    (p/'sources.md').write_text(source)
    spec=importlib.util.spec_from_file_location('preflight',R/'render/tools/preflight.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);mod.MIN_IMAGES=11;mod.MAX_IMAGES=11
    out=io.StringIO()
    with contextlib.redirect_stdout(out):report=mod.inspect(p,None)
    assert not report.failed,out.getvalue()
    (p/'evidence/preflight.txt').write_text(out.getvalue()+'\nPASS 내용10장+CTA1장 / 원본사진 SHA-256 10개 고유 / 최신 CTA 일치 / 글자 경계 검사\n')
    dest=MEDIA/f'hypefi-{n}';dest.mkdir(exist_ok=True)
    for name in [f'{i:02d}.jpg' for i in range(1,12)]+['caption.txt','alt.json','sources.md']:shutil.copy2(p/name,dest/name)
    doc='초안 상태: 클로드 검수 전\n\n'+f'hypefi-{n} {a["title"]}\n인스타그램 게시·예약·대기열 등록 금지.\n별도 게시 지시 전에는 올리지 않습니다.\n'+f'로컬 산출물 render/posts/{a["folder"]}/\n내용 10장과 최신 공통 CTA 1장입니다.\n전 장 사진 배경 1080x1350 JPEG입니다.\n\n공식 출처\n'+'\n'.join(a['urls'])+'\n\n이미지 URL\n'
    doc+='\n'.join(f'{i:02d} https://week-ends.github.io/hypefi-media/hypefi-{n}/{i:02d}.jpg' for i in range(1,12))+'\n\n캡션\n'+caption+'\n대체 텍스트\n'+'\n'.join(alts)+'\n\n사진·조건 근거\n'+source+'\n프리플라이트\n'+out.getvalue()
    (R/f'MUSE-PUBLISH-hypefi-{n}.md').write_text(doc)
    sheet=Image.new('RGB',(2160,2025),'#222222')
    for i in range(1,12):
        im=Image.open(p/f'{i:02d}.jpg');im.thumbnail((540,675));sheet.paste(im,(((i-1)%4)*540,((i-1)//4)*675))
    sheet.save(p/'evidence/render-contact.jpg',quality=92)
    print(n,report.counts,'caption',len(caption))

if __name__=='__main__':
    cta()
    for n in DATA:build(n)
