// Renders a scene page to JPEG frames with several pages in parallel, then encodes them.
// usage: node render_par.js OUT.mp4 DURATION PAGE FPS WORKERS [START_SECONDS]
const {chromium}=require('playwright');const {spawnSync}=require('child_process');const fs=require('fs');
const OUT=process.argv[2]||'silent5.mp4',D=+(process.argv[3]||46),PAGE=process.argv[4]||'video3.html',FPS=+(process.argv[5]||60),W=+(process.argv[6]||4),ST=+(process.argv[7]||0);
const DIR=__dirname+'/frames';fs.rmSync(DIR,{recursive:true,force:true});fs.mkdirSync(DIR);
const N=Math.round(FPS*D),F0=Math.round(FPS*ST);
(async()=>{const b=await chromium.launch();let done=0;
  await Promise.all([...Array(W)].map(async(_,w)=>{
    const pg=await b.newPage({viewport:{width:1080,height:1920}});
    await pg.goto('file://'+__dirname+'/'+PAGE);await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(800);
    for(let f=w;f<N;f+=W){await pg.evaluate(t=>render(t),(f+F0)/FPS);
      await pg.screenshot({path:`${DIR}/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:94});
      if(++done%300===0)console.log('frames',done,'/',N)}
  }));
  await b.close();
  const r=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate',String(FPS),'-i',DIR+'/%05d.jpg','-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-profile:v','high','-movflags','+faststart',OUT],{stdio:'inherit'});
  fs.rmSync(DIR,{recursive:true,force:true});console.log('done',r.status)})();
