"""앱 묶음(AAB) 확인: 본체와 그림 묶음의 크기, 웹 빌드에 있어야 할 파일이 다 들었는지 본다.

    python3 scripts/app-bundle-check.py <파일.aab>
"""
import os, sys, zipfile

BASE, PACK = 200, 1500      # 구글플레이 한도(MB, 내려받는 크기): 본체, 그림 묶음
z = zipfile.ZipFile(sys.argv[1])
size, have = {}, set()
for f in z.infolist():
    part = f.filename.split('/')[0]
    size[part] = size.get(part, 0)+f.compress_size
    if '/assets/dongne/' in f.filename:
        have.add(f.filename.split('/assets/dongne/')[1])
want = {os.path.relpath(os.path.join(d, n), 'public') for d, _, names in os.walk('public') for n in names}
lost = sorted(want-have)
print(f"- 본체 {size.get('base', 0)/1e6:.0f}MB, 그림 묶음 {size.get('cityart', 0)/1e6:.0f}MB, 게임 파일 {len(have)}개")
bad = [f'빠진 파일 {len(lost)}개: {lost[:5]}'] if lost else []
bad += [f'{k} 한도 {m}MB를 넘음' for k, m in (('base', BASE), ('cityart', PACK)) if size.get(k, 0) > m*1e6]
bad += [f'{n} 없음' for n in ('index.html',) if n not in have]
print('- '+('; '.join(bad) or '빠진 파일 없음, 크기 한도 안'))
sys.exit(bool(bad))
