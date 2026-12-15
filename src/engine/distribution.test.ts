import {it} from 'vitest';
import * as E from './engine';
import {botAction} from './ai';
import {Rng} from './rng';
import {CHARACTERS} from '../characters';
it('paired games',()=>{
 const original=Math.random;
 try{
 for(const count of [2,4]){
  const N=300;
  let bankrupt=0, early=0, biggest=0, high=0, share=0, held=0, earlyEnd=0, lock=0;
  for(let g=0;g<N;g++){
   const random=new Rng(g*37+42);
   Math.random=()=>random.float();
   const chars=random.shuffle(CHARACTERS.map(c=>c.id)).slice(0,count);
   const pack=['dangjin','chungnam','pyeongtaek','seosan','suncheon'][g%5];
   let s=E.createGame(chars.map((char,i)=>({id:String(i),name:char,char,bot:true})),{seed:11+7919*g,turnLimit:20,pack});
   let leader=-1,max=0;
   for(let steps=0;!s.winner;steps++){
     if(steps>3000)throw Error('stall');
     const seat=s.pending!.actor;
     const r=E.act(s,seat,botAction(s,seat,2));
     if(!r.ok)throw Error(r.error);
     s=r.state;
     for(const e of s.events)if(e.type==='toll')max=Math.max(max,e.amount);
     if(leader===-1 && s.round>=11){
       leader=E.alive(s).sort((a,b)=>E.assets(s,b)-E.assets(s,a))[0];
       early+=count-E.alive(s).length;
     }
   }
   if(leader!==-1){held++;if(s.winner.seats.includes(leader))lock++}
   if(s.round<=10)earlyEnd++;
   const a=E.alive(s).map(i=>E.assets(s,i));
   share+=Math.max(...a)/a.reduce((v,w)=>v+w,0);
   biggest=Math.max(max,biggest);
   if(max>=2000000)high++;
   bankrupt+=count-a.length;
  }
  console.log('DISTRIBUTION',JSON.stringify({count,N,bankrupt,early,biggest,high,avgShare:share/N,held,lock,earlyEnd}));
 }
 }finally{Math.random=original}
},150000);
