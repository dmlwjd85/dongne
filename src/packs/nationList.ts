/* 전국편 도시 목록. scripts/nation/publish.py가 만든 파일이라 손으로 고치지 않는다. */
import { andong } from './andong';
import andongCity from './andong/city.json';
import { ansan } from './ansan';
import ansanCity from './ansan/city.json';
import { anseong } from './anseong';
import anseongCity from './anseong/city.json';
import { anyang } from './anyang';
import anyangCity from './anyang/city.json';
import { bucheon } from './bucheon';
import bucheonCity from './bucheon/city.json';
import { changwon } from './changwon';
import changwonCity from './changwon/city.json';
import { cheongju } from './cheongju';
import cheongjuCity from './cheongju/city.json';
import { chuncheon } from './chuncheon';
import chuncheonCity from './chuncheon/city.json';
import { chungju } from './chungju';
import chungjuCity from './chungju/city.json';
import { daegu } from './daegu';
import daeguCity from './daegu/city.json';
import { dongducheon } from './dongducheon';
import dongducheonCity from './dongducheon/city.json';
import { donghae } from './donghae';
import donghaeCity from './donghae/city.json';
import { gangneung } from './gangneung';
import gangneungCity from './gangneung/city.json';
import { geoje } from './geoje';
import geojeCity from './geoje/city.json';
import { gimcheon } from './gimcheon';
import gimcheonCity from './gimcheon/city.json';
import { gimhae } from './gimhae';
import gimhaeCity from './gimhae/city.json';
import { gimje } from './gimje';
import gimjeCity from './gimje/city.json';
import { gimpo } from './gimpo';
import gimpoCity from './gimpo/city.json';
import { goyang } from './goyang';
import goyangCity from './goyang/city.json';
import { gumi } from './gumi';
import gumiCity from './gumi/city.json';
import { gunpo } from './gunpo';
import gunpoCity from './gunpo/city.json';
import { gunsan } from './gunsan';
import gunsanCity from './gunsan/city.json';
import { guri } from './guri';
import guriCity from './guri/city.json';
import { gwacheon } from './gwacheon';
import gwacheonCity from './gwacheon/city.json';
import { gwangju } from './gwangju';
import gwangjuCity from './gwangju/city.json';
import { gwangjugg } from './gwangjugg';
import gwangjuggCity from './gwangjugg/city.json';
import { gwangmyeong } from './gwangmyeong';
import gwangmyeongCity from './gwangmyeong/city.json';
import { gwangyang } from './gwangyang';
import gwangyangCity from './gwangyang/city.json';
import { gyeongsan } from './gyeongsan';
import gyeongsanCity from './gyeongsan/city.json';
import { hanam } from './hanam';
import hanamCity from './hanam/city.json';
import { hwaseong } from './hwaseong';
import hwaseongCity from './hwaseong/city.json';
import { icheon } from './icheon';
import icheonCity from './icheon/city.json';
import { iksan } from './iksan';
import iksanCity from './iksan/city.json';
import { incheon } from './incheon';
import incheonCity from './incheon/city.json';
import { jecheon } from './jecheon';
import jecheonCity from './jecheon/city.json';
import { jeju } from './jeju';
import jejuCity from './jeju/city.json';
import { jeongeup } from './jeongeup';
import jeongeupCity from './jeongeup/city.json';
import { jeonju } from './jeonju';
import jeonjuCity from './jeonju/city.json';
import { jinju } from './jinju';
import jinjuCity from './jinju/city.json';
import { miryang } from './miryang';
import miryangCity from './miryang/city.json';
import { mokpo } from './mokpo';
import mokpoCity from './mokpo/city.json';
import { mungyeong } from './mungyeong';
import mungyeongCity from './mungyeong/city.json';
import { naju } from './naju';
import najuCity from './naju/city.json';
import { namwon } from './namwon';
import namwonCity from './namwon/city.json';
import { namyangju } from './namyangju';
import namyangjuCity from './namyangju/city.json';
import { osan } from './osan';
import osanCity from './osan/city.json';
import { paju } from './paju';
import pajuCity from './paju/city.json';
import { pocheon } from './pocheon';
import pocheonCity from './pocheon/city.json';
import { pohang } from './pohang';
import pohangCity from './pohang/city.json';
import { sacheon } from './sacheon';
import sacheonCity from './sacheon/city.json';
import { sangju } from './sangju';
import sangjuCity from './sangju/city.json';
import { sejong } from './sejong';
import sejongCity from './sejong/city.json';
import { seogwipo } from './seogwipo';
import seogwipoCity from './seogwipo/city.json';
import { seongnam } from './seongnam';
import seongnamCity from './seongnam/city.json';
import { siheung } from './siheung';
import siheungCity from './siheung/city.json';
import { sokcho } from './sokcho';
import sokchoCity from './sokcho/city.json';
import { suwon } from './suwon';
import suwonCity from './suwon/city.json';
import { taebaek } from './taebaek';
import taebaekCity from './taebaek/city.json';
import { tongyeong } from './tongyeong';
import tongyeongCity from './tongyeong/city.json';
import { uijeongbu } from './uijeongbu';
import uijeongbuCity from './uijeongbu/city.json';
import { uiwang } from './uiwang';
import uiwangCity from './uiwang/city.json';
import { ulsan } from './ulsan';
import ulsanCity from './ulsan/city.json';
import { wonju } from './wonju';
import wonjuCity from './wonju/city.json';
import { yangju } from './yangju';
import yangjuCity from './yangju/city.json';
import { yangsan } from './yangsan';
import yangsanCity from './yangsan/city.json';
import { yeoju } from './yeoju';
import yeojuCity from './yeoju/city.json';
import { yeongcheon } from './yeongcheon';
import yeongcheonCity from './yeongcheon/city.json';
import { yeongju } from './yeongju';
import yeongjuCity from './yeongju/city.json';
import { yeosu } from './yeosu';
import yeosuCity from './yeosu/city.json';
import { yongin } from './yongin';
import yonginCity from './yongin/city.json';
import type { RegionPack } from './types';

export const NATION: Record<string, { pack: RegionPack; city: unknown }> = {
  andong: { pack: andong, city: andongCity },
  ansan: { pack: ansan, city: ansanCity },
  anseong: { pack: anseong, city: anseongCity },
  anyang: { pack: anyang, city: anyangCity },
  bucheon: { pack: bucheon, city: bucheonCity },
  changwon: { pack: changwon, city: changwonCity },
  cheongju: { pack: cheongju, city: cheongjuCity },
  chuncheon: { pack: chuncheon, city: chuncheonCity },
  chungju: { pack: chungju, city: chungjuCity },
  daegu: { pack: daegu, city: daeguCity },
  dongducheon: { pack: dongducheon, city: dongducheonCity },
  donghae: { pack: donghae, city: donghaeCity },
  gangneung: { pack: gangneung, city: gangneungCity },
  geoje: { pack: geoje, city: geojeCity },
  gimcheon: { pack: gimcheon, city: gimcheonCity },
  gimhae: { pack: gimhae, city: gimhaeCity },
  gimje: { pack: gimje, city: gimjeCity },
  gimpo: { pack: gimpo, city: gimpoCity },
  goyang: { pack: goyang, city: goyangCity },
  gumi: { pack: gumi, city: gumiCity },
  gunpo: { pack: gunpo, city: gunpoCity },
  gunsan: { pack: gunsan, city: gunsanCity },
  guri: { pack: guri, city: guriCity },
  gwacheon: { pack: gwacheon, city: gwacheonCity },
  gwangju: { pack: gwangju, city: gwangjuCity },
  gwangjugg: { pack: gwangjugg, city: gwangjuggCity },
  gwangmyeong: { pack: gwangmyeong, city: gwangmyeongCity },
  gwangyang: { pack: gwangyang, city: gwangyangCity },
  gyeongsan: { pack: gyeongsan, city: gyeongsanCity },
  hanam: { pack: hanam, city: hanamCity },
  hwaseong: { pack: hwaseong, city: hwaseongCity },
  icheon: { pack: icheon, city: icheonCity },
  iksan: { pack: iksan, city: iksanCity },
  incheon: { pack: incheon, city: incheonCity },
  jecheon: { pack: jecheon, city: jecheonCity },
  jeju: { pack: jeju, city: jejuCity },
  jeongeup: { pack: jeongeup, city: jeongeupCity },
  jeonju: { pack: jeonju, city: jeonjuCity },
  jinju: { pack: jinju, city: jinjuCity },
  miryang: { pack: miryang, city: miryangCity },
  mokpo: { pack: mokpo, city: mokpoCity },
  mungyeong: { pack: mungyeong, city: mungyeongCity },
  naju: { pack: naju, city: najuCity },
  namwon: { pack: namwon, city: namwonCity },
  namyangju: { pack: namyangju, city: namyangjuCity },
  osan: { pack: osan, city: osanCity },
  paju: { pack: paju, city: pajuCity },
  pocheon: { pack: pocheon, city: pocheonCity },
  pohang: { pack: pohang, city: pohangCity },
  sacheon: { pack: sacheon, city: sacheonCity },
  sangju: { pack: sangju, city: sangjuCity },
  sejong: { pack: sejong, city: sejongCity },
  seogwipo: { pack: seogwipo, city: seogwipoCity },
  seongnam: { pack: seongnam, city: seongnamCity },
  siheung: { pack: siheung, city: siheungCity },
  sokcho: { pack: sokcho, city: sokchoCity },
  suwon: { pack: suwon, city: suwonCity },
  taebaek: { pack: taebaek, city: taebaekCity },
  tongyeong: { pack: tongyeong, city: tongyeongCity },
  uijeongbu: { pack: uijeongbu, city: uijeongbuCity },
  uiwang: { pack: uiwang, city: uiwangCity },
  ulsan: { pack: ulsan, city: ulsanCity },
  wonju: { pack: wonju, city: wonjuCity },
  yangju: { pack: yangju, city: yangjuCity },
  yangsan: { pack: yangsan, city: yangsanCity },
  yeoju: { pack: yeoju, city: yeojuCity },
  yeongcheon: { pack: yeongcheon, city: yeongcheonCity },
  yeongju: { pack: yeongju, city: yeongjuCity },
  yeosu: { pack: yeosu, city: yeosuCity },
  yongin: { pack: yongin, city: yonginCity },
};
