import { PACKS } from '../packs';
import { PACK_UI } from '../living/packsel';
import { arrivalOf, guideLine, voiceMark } from './audio';
import LINES from './lines.json';

/** 안내원이 하는 말 전부: 지문 → 글. 녹음할 글을 뽑고 빠진 녹음을 찾을 때만 쓴다(게임에는 들어가지 않는다) */
export function guideTexts(): Map<string, string> {
  const all = new Map<string, string>();
  const add = (line: { text: string } | null) => {
    if (line) all.set(voiceMark(line.text), line.text);
  };
  for (const key of Object.keys(LINES.guide)) add(guideLine(key));
  for (const [id, pack] of Object.entries(PACKS)) {
    const { voice } = PACK_UI[id];
    pack.tiles.forEach((t, i) => add(arrivalOf(voice, t.kind, i)));
    add(guideLine(`${voice}season-spring`));
  }
  return all;
}
