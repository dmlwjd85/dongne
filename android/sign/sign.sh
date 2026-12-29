#!/usr/bin/env bash
# 업로드 키를 옮기지 않고 서명한다. 키와 비밀번호는 선생님 컴퓨터에서만 쓴다.
#   sign.sh prepare <서명 전.aab> <폴더>                  → 폴더에 base.aab와, 노트북으로 보낼 laptop/을 만든다
#   sign.sh finish  <base.aab> <UPLOAD.RSA> <서명된.aab>  → 노트북에서 만든 서명을 끼우고 검사한다
set -euo pipefail
cert="${CERT:-$(cd "$(dirname "$0")" && pwd)/upload_certificate_v2.pem}"
fp() { grep -oE '([0-9A-F]{2}:){31}[0-9A-F]{2}' | head -1; }
tmp="$(mktemp -d)"; trap 'rm -r "$tmp"' EXIT
if [[ "$1" == prepare ]]; then
  # 파일 목록과 해시(MANIFEST.MF, UPLOAD.SF)는 어떤 키로 만들어도 같다. 한 번 쓰고 버리는 키로 만든다.
  dir="$3"; pw="$(openssl rand -hex 12)"; mkdir -p "$dir/laptop"
  keytool -genkeypair -storetype PKCS12 -keystore "$tmp/k.p12" -storepass "$pw" -alias upload -keyalg RSA -keysize 2048 -dname CN=throwaway >/dev/null 2>&1
  jarsigner -sigalg SHA256withRSA -digestalg SHA-256 -keystore "$tmp/k.p12" -storepass "$pw" -signedjar "$dir/base.aab" "$2" upload >/dev/null
  unzip -p "$dir/base.aab" META-INF/UPLOAD.SF > "$dir/laptop/UPLOAD.SF"
  cp "$cert" "$dir/laptop/upload_certificate_v2.pem"; cp "$(dirname "$0")"/{sign.ps1,SIGN.bat} "$dir/laptop/"
else
  out="$(realpath -m "$4")"; mkdir -p "$tmp/META-INF"; cp "$3" "$tmp/META-INF/UPLOAD.RSA"; unzip -p "$2" META-INF/UPLOAD.SF > "$tmp/UPLOAD.SF"
  openssl cms -verify -binary -inform DER -in "$3" -content "$tmp/UPLOAD.SF" -noverify -certfile "$cert" -out /dev/null
  cp "$2" "$out"; (cd "$tmp" && zip -q "$out" META-INF/UPLOAD.RSA)
  jarsigner -verify "$out" | grep -q 'jar verified'
  want="$(openssl x509 -in "$cert" -noout -fingerprint -sha256 | fp)"; got="$(keytool -printcert -jarfile "$out" | fp)"
  [[ "$got" == "$want" ]] || { echo "인증서 지문이 다릅니다: $got"; exit 1; }
  echo "- 서명 확인: 업로드 키 SHA256 $got"
fi
