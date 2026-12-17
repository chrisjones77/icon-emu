/* Native Quantum C / QNX 2 ICON proof of concept. K&R C, no ELKS runtime.
 * Start from the text console with echo/edit disabled (see README).
 * Q quits; ACTION or Space on the beaver plays our original LPC voice.
 */
#include <stdio.h>
#include "font.h"
#include "voice.h"
#define PORTB 0xF983
unsigned char saved[19200], canvas[19200], backdrop[19200];
struct message { int command, count; unsigned char frames[480]; } msg, speech_reply;
int cx=245, cy=123, tick=0, talking=0, spoken=0, moved=0, admin, lastkey=0, sent=0;
unsigned screen_seg;

pixel(x,y,c)
int x,y,c;
{
 unsigned char *p; int shift;
 if(x<0 || x>=320 || y<0 || y>=240) return;
 p=canvas+y*80+x/4; shift=(x&3)*2;
 *p=(*p & ~(3<<shift)) | (c<<shift);
}
box(x,y,w,h,c)
int x,y,w,h,c;
{
 int i,j,end; unsigned char *p; int packed;
 if(x<0 || y<0 || x+w>320 || y+h>240) {
  for(j=y;j<y+h;++j)for(i=x;i<x+w;++i)pixel(i,j,c);
  return;
 }
 packed=c*85;
 for(j=y;j<y+h;++j) {
  i=x;end=x+w;
  while(i<end && (i&3))pixel(i++,j,c);
  p=canvas+j*80+i/4;
  while(i+4<=end){*p++=packed;i+=4;}
  while(i<end)pixel(i++,j,c);
 }
}
ellipse(x,y,rx,ry,c)
int x,y,rx,ry,c;
{
 int a,b; long rr,xx,yy;
 a=rx;rr=(long)rx*rx*ry*ry;
 for(b=0;b<=ry;++b) {
  yy=(long)b*b*rx*rx;
  while(a>0 && (long)a*a*ry*ry+yy>rr)--a;
  box(x-a,y+b,a*2+1,1,c);
  if(b)box(x-a,y-b,a*2+1,1,c);
 }
}
label(x,y,s,c)
int x,y,c; char *s;
{
 int k,a,b;
 while(*s) {
  for(k=0;glyph_keys[k] && glyph_keys[k]!=*s;++k);
  if(glyph_keys[k]) for(b=0;b<7;++b) for(a=0;a<5;++a)
   if(glyphs[k][b] & (16>>a)) pixel(x+a,y+b,c);
  x+=6; ++s;
 }
}
find_screen()
{
 unsigned *p,seg;
 set_extra_segment(0); p=0x182;seg=@p;
 p=0x180;p=@p+((io_in(PORTB)&1)?0x62:0x54);
 set_extra_segment(seg);screen_seg=@p;
 set_extra_segment(screen_seg);
}
present()
{
 memxcpy(screen_seg,0,my_ds(),canvas,19200);
}

scene()
{
 int i,bob,look,hand;
 memset(canvas,0,19200);
 label(34,12,"WASI RIVER BLUEGRASS",3);
 label(65,25,"QNX BEAVER LAB",2);
 box(8,39,304,2,3);
 /* River, reeds and bubbles. */
 for(i=0;i<320;i+=16) box(i,197+((i/16+tick/3)&1)*3,10,2,2);
 for(i=0;i<6;++i) ellipse(231+i*13,183-((tick*3+i*19)%110),2,3,2);
 bob=(tick/5)&1; look=cx<126?-2:2; hand=(tick&2)?4:0;
 /* Tail and overalls. */
 ellipse(64,162,29,17,2); box(43,160,38,2,0);
 ellipse(125,160,42,35,2); box(97,141,56,42,3);
 box(101,142,8,20,2);box(141,142,8,20,2);
 ellipse(101,191,19,7,2);ellipse(150,191,19,7,2);
 /* Big expressive beaver face. */
 ellipse(88,78+bob,14,16,2);ellipse(163,78+bob,14,16,2);
 ellipse(88,78+bob,7,8,0);ellipse(163,78+bob,7,8,0);
 ellipse(126,106+bob,48,39,2);
 ellipse(109,98+bob,12,15,3);ellipse(143,98+bob,12,15,3);
 if(tick%42<39) {ellipse(110+look,100+bob,4,6,0);ellipse(144+look,100+bob,4,6,0);}
 else {box(99,98+bob,20,3,0);box(133,98+bob,20,3,0);}
 ellipse(126,118+bob,27,14,3);ellipse(126,110+bob,10,6,0);
 ellipse(126,130+bob,15,talking && (tick&1)?10:5,0);
 box(117,122+bob,8,11,3);box(127,122+bob,8,11,3);
 /* Banjo and picking paw. */
 box(157,143,37,6,2);box(187,137,9,17,3);
 ellipse(147,165,23,25,0);ellipse(147,165,20,22,3);
 ellipse(147,165,15,17,2);box(144,145,2,40,3);box(151,145,2,40,3);
 ellipse(135+hand,158+hand,10,7,2);
 if(talking) {label(210,77,"WELCOME,",3);label(204,89,"RIVER KEEPERS!",3);}
 else {label(208,77,"ROLL OVER",3);label(208,89,"AND CLICK!",3);}
 box(202,137,107,24,cx>=202 && cy>=137 && cy<161?3:2);
 label(218,145,"SAY HELLO",0);
 label(15,213,"TRACKBALL: MOVE  ACTION: TALK",3);
 label(15,226,"Q: QUIT   NATIVE QNX C + SPEECH",2);
}
animate()
{
 int i,look;
 memcpy(canvas,backdrop,19200);
 look=cx<126?-2:2;
 ellipse(109,98,12,15,3);ellipse(143,98,12,15,3);
 if(tick%42<39) {ellipse(110+look,100,4,6,0);ellipse(144+look,100,4,6,0);}
 else {box(99,98,20,3,0);box(133,98,20,3,0);}
 ellipse(126,132,15,9,2);ellipse(126,130,15,talking && (tick&1)?9:5,0);
 box(117,122,8,11,3);box(127,122,8,11,3);
 box(200,70,118,34,0);
 if(talking){label(210,77,"WELCOME,",3);label(204,89,"RIVER KEEPERS!",3);}
 else {label(208,77,"ROLL OVER",3);label(208,89,"AND CLICK!",3);}
 box(202,137,107,24,cx>=202 && cy>=137 && cy<161?3:2);label(218,145,"SAY HELLO",0);
 ellipse(135+((tick&2)?4:0),158+((tick&2)?4:0),10,7,2);
 box(205,164,104,30,0);
 for(i=0;i<5;++i)ellipse(215+i*20,188-((tick*2+i*5)%21),2,3,2);
 /* High contrast pointer. */
 for(i=0;i<9;++i) {box(cx,cy+i,i/2+1,1,3);pixel(cx-1,cy+i,0);}
}
voice_start()
{
 spoken++; talking=32;
 /* Feed at most one 40-frame message per animation step. */
}
voice_pump()
{
 static int next=-1; int i,n,result;
 if(talking==32) next=0;
 if(next<0 || !admin) return;
 n=VOICE_FRAMES-next;if(n>40)n=40;
 msg.command=1;msg.count=n;
 for(i=0;i<n*12;++i) msg.frames[i]=voice_data[next*12+i];
 result=send(admin,&msg,&speech_reply,484);
 if(result>0 && speech_reply.command!=1) {sent+=n;next+=n;if(next>=VOICE_FRAMES)next=-1;}
}
main()
{
 unsigned char *p; unsigned mode,colours; int i,x,y,oldx,oldy,ch,dx,dy;
 mode=io_in(PORTB)&4; colours=nv_read(11); admin=speech_tid(19);
 find_screen();p=0;for(i=0;i<19200;++i)saved[i]=@p++;
 io_out(PORTB,io_in(PORTB)&~4);
 io_out(0xF900,4);io_out(0xF902,0);io_out(0xF904,11);io_out(0xF906,15);
 track_start();oldx=track_x();oldy=track_y();
 scene();memcpy(backdrop,canvas,19200);
 for(;;) {
  x=track_x();y=track_y();dx=x-oldx;dy=oldy-y;oldx=x;oldy=y;
  if(dx || dy)moved++;
  cx+=dx;cy+=dy;if(cx<1)cx=1;if(cx>310)cx=310;if(cy<42)cy=42;if(cy>202)cy=202;
  if(char_waiting(stdin)>0) {
   ch=getchar() & 255;if(ch=='q' || ch=='Q')break;
   lastkey=ch;
   if((ch==128 || ch==141 || ch==253 || ch==251 || ch==' ') && !talking && ((cx>65 && cx<180) || (cx>=202 && cy>=137 && cy<161)))voice_start();
  }
  voice_pump();animate();present();if(talking)talking--;tick++;
  set_timer(0,1,1);
 }
 track_stop();
 set_extra_segment(screen_seg);p=0;for(i=0;i<19200;++i)@p++=saved[i];
 for(i=0;i<4;++i)io_out(0xF900+i*2,(colours>>(i*4))&15);
 io_out(PORTB,(io_in(PORTB)&~4)|mode);
 printf("QNX demo complete: moves=%d, voices=%d, speech_tid=%d, frames=%d, lastkey=%d, ticks=%d\n",moved,spoken,admin,sent,lastkey,tick);
 return 0;
}
