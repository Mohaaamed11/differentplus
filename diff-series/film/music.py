# Score + sound design for the animated Part 1 (85.6 s). All synthesised, no samples.
import re,sys,json; V='/home/user/different-plus/video/'; sys.path.insert(0,V)
src=open(V+'ep1_score.py').read().split('# ---------------------------------------------------------------- arrangement')[0].replace('D = 138.0','D = 86.0')
exec(src)
C,G,Am,F,Em,Dm=[60,64,67],[55,59,62],[57,60,64],[53,57,60],[52,55,59],[50,53,57]
HOOK=[(0,76),(2,79),(4,84),(6,83),(8,79),(10,76),(12,74),(14,76)]
# cold open
chords([[45,52,57]],0,3.5,3.5,.15,600); add(mus,riser(1.6,90,700),1.95,.28)
add(sfx,trailer_hit(1.0),3.54,.9); add(mus,gold_chord((220,277.2,329.6,440,554.4),2.8),3.56,.42); add(sfx,sparkle(1.4),4.3,.22); add(sfx,whoosh(.5),5.75,.4)
# pitch: playful, light
P=6.125; chords([C,G,Am,F],P,P+8.8,2,.12,1500); drums(P,P+8.8,mode='light',g=.8); motif([(0,72),(3,76),(6,79),(10,76)],P,P+8.8,2,.07)
drums(P+8.9,P+10.4,mode='build',g=.8); add(mus,riser(1.4,110,880),P+8.95,.2)
add(sfx,thump(),P+10.45,.9); add(sfx,whoosh(.45),P+10.5,.45); add(sfx,thump(),P+11.15,.5); add(sfx,crowd(2.4),P+11.15,.28)
chords([F,G,C],P+11.2,23.2,2,.12,1800); drums(P+11.2,23.1,mode='light')
# celebration + who is Diff
Q=23.125; add(sfx,crowd(3.0),Q+.1,.25); chords([C,G,Am,F],Q,Q+7.7,2,.13,2200); drums(Q,Q+7.5,g=.8); bass([48,43,45,41],Q,Q+7.5,2,.4); motif(HOOK,Q,Q+7.5,2,.1)
add(sfx,whoosh(.6),Q+6.8,.35); add(sfx,sparkle(1.8),Q+7.9,.4); add(mus,gold_chord((261.6,329.6,392,523.3),2.4),Q+7.9,.32); add(sfx,reverse_of(gold_chord((261.6,392,523.3)),.9),Q+9.0,.25)
# family
R=33.0417; chords([C,F,G,C],R,R+11.2,2,.12,1500); drums(R,R+11.0,mode='light',g=.8); bass([48,53,55,48],R,R+11,2,.3); motif([(0,79),(4,76),(8,72),(12,74)],R+2,R+10.8,4,.07,True)
add(mus,warm_swell((174.6,220,261.6,349.2),2.2),R+12.35,.22); add(sfx,sparkle(1.2),R+12.5,.2)
chords([F,G,C],R+13.5,R+17,1.2,.12,1700); drums(R+13.5,R+16,mode='light'); add(sfx,crowd(1.6),R+15.7,.12)
# night
N1=50.0417; chords([Am,[53,57,64]],N1,60.2,3,.15,650)
for k,m in enumerate([69,72,76,74,72,69,71,64,69,72]): add(mus,verb(bell(m,1.6,True),.5,2.2,.9),N1+.3+k,.1,(-.3,.3)[k%2])
for k in range(6): add(sfx,clock_tick(k%2==0),N1+.3+k*.42,.10,.3)
for t in (52.95,55.15): add(sfx,swish(),t,.3)
add(mus,riser(1.2,90,420),58.95,.16)
# bed + comments
X=60.125; chords([Am,Dm],X,X+9,3,.12,700); motif([(0,57),(4,60),(8,64),(12,63)],X+3,X+9,2,.10,True); drums(X+3,X+9,mode='lofi',g=.5)
for t in (6.95,7.35,7.75,8.1): add(sfx,bloop(),X+t,.35,(-.3,.3)[int(t*10)%2]); 
add(sfx,notif(),X+7.0,.22); add(sfx,whoosh(.5),X+8.8,.35)
# mirror
chords([[45,52,57]],X+9.2,X+13.4,4.2,.15,550)
for k in range(5): add(mus,heartbeat(),X+9.6+k*.8,.3)
add(mus,riser(2.0,80,620),X+11.4,.2); chords([F,G,Am],X+13.4,X+16.7,1.1,.17,2400); drums(X+13.4,X+16.6,mode='build',g=.9); add(mus,braam(55,2.4),X+13.4,.18)
add(sfx,tape_stop(.8),X+16.75,.5)
for k,m in enumerate((64,63,57)): add(mus,verb(bell(m,1.6,True),.5,2,.8),X+17.95+k*.75,.14)
# end card
E_=80.125; add(sfx,trailer_hit(.7),E_+.02,.6); add(mus,gold_chord((220,277.2,329.6,440),2.6),E_+.05,.35); chords([F,G,C],E_+.1,85.6,1.85,.13,1900); drums(E_+.35,E_+4.3,g=.7); motif(HOOK,E_+.35,E_+4.2,2,.1); add(sfx,bloop(),E_+.95,.35); add(sfx,sparkle(1.6),E_+1.4,.25)
n=int(85.625*SR)
for b,o in((mus,'mus'),(sfx,'sfx')):
    b=b[:n]; f=np.ones(n); k=int(.9*SR); f[-k:]=np.linspace(1,0,k); b=b*f[:,None]; print(o,np.abs(b).max()); np.save('/tmp/claude-0/s/153378744349/scratchpad/build/'+o+'.npy',b.astype(np.float32))
