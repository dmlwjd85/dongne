// npx vite-node scripts/skill-balance.ts > results.jsonl
// All 126 combinations play every seat. Run in an isolated process so both
// bot gauge choices and engine dice are reproducible, even across packs.
import {act, createGame} from '../src/engine/engine';
import {botAction} from '../src/engine/ai';
import {Rng} from '../src/engine/rng';
import {CHARACTERS} from '../src/characters';
import {PACKS} from '../src/packs';

const ids=CHARACTERS.map(c=>c.id);
const lineups:string[][]=[];
function choose(rest:string[], team:string[]=[]){
  if(team.length===4){lineups.push(team);return}
  rest.forEach((c,j)=>choose(rest.slice(j+1),team.concat(c)));
}
choose(ids);
const systemRandom=Math.random;
for(const turns of [20,15,30]){
  for (const pack of Object.keys(PACKS)){
    const stats=Object.fromEntries(ids.map(k=>[k,{games:0,win:0,ult:0,passive:0,deal:0}]));
    for(let i=0;i<(turns===20?4:2)*lineups.length;i++){
      const key=turns*10000000+i*7907;
      const order=new Rng(key).shuffle(lineups[i%lineups.length]);
      for(let j=0;j<4;j++){
        const pick=order.slice(j).concat(order.slice(0,j));
        const seed=key+j*98731;
        const rng=new Rng(seed^0x3171);
        Math.random=()=>rng.float();
        const used=new Set<string>();
        let s=createGame(pick.map((char,n)=>({id:'p'+n,name:char,char,bot:true,botLevel:2})),{seed,turnLimit:turns,pack});
        let steps=0;
        while(!s.winner){
          const seat=s.pending!.actor;
          const action=botAction(s,seat,2);
          const r=act(s,seat,action);
          if(!r.ok||++steps>20000)throw Error(JSON.stringify({pack,seed,seat,action}));
          for(const e of r.state.events){
            if(e.type==='skill'&&!e.ult)used.add(e.char);
            if(e.type==='island'&&pick[e.seat]==='heojun')used.add('heojun');
            if(e.type==='dice'&&pick[e.seat]==='yeongsil'&&e.dice.length===2&&action.type==='roll'&&action.gauge!=null)used.add('yeongsil');
            if(e.type==='buy'&&pick[e.seat]==='sunsin'&&PACKS[pack].tiles[e.tile].sea)used.add('sunsin');
          }
          if(action.type==='march'&&action.tiles.length)stats.gwansun.deal++;
          s=r.state;
        }
        if(s.players.some(p=>p.char==='saimdang'&&p.laps))used.add('saimdang');
        for(const [seat,char] of pick.entries()){
          const row=stats[char];
          row.games++;if(used.has(char))row.passive++;
          if(s.players[seat].ult)row.ult++;
          if(s.winner.seats.includes(seat))row.win+=1/s.winner.seats.length;
        }
      }
    }
    Math.random=systemRandom;
    console.log(JSON.stringify({pack,turns,stats}));
  }
}
