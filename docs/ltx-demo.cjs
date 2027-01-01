const fs = require('node:fs');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const [root, output] = process.argv.slice(2);
assert(root && output, 'Usage: node docs/ltx-demo.cjs USER_WORKSPACE OUTPUT.html');
const ids = ['66e26a567b8c47399ea3a18a241f9526','c91fc28e29074b96adf8989bd8f0458b','aaf81c6924574766a76f3a7caa26e04d','7e799f5b426e43418e277dc1af9b3f30'];
const baseline = [];
const runs = ids.map((id,i)=>{
  const job = 602+i, name = 'ABCD'[i];
  const log = fs.readFileSync(`${root}/logs/${id}/slurm_${job}.out`,'utf8');
  assert(!/ERROR|Traceback|Loss: (nan|inf)/i.test(log));
  const dir = `${root}/experiments/ltx2/sweep-20270101-${name.toLowerCase()}`;
  const cfg = fs.readFileSync(`${dir}/config.yaml`,'utf8');
  const rank = i<2?16:32, lr=i%2?'5e-5':'1e-4';
  assert.equal(+cfg.match(/  rank: (\d+)/)[1],rank);
  assert.equal(+cfg.match(/  alpha: (\d+)/)[1],rank);
  assert.equal(+cfg.match(/  learning_rate: (\S+)/)[1],+lr);
  const loss = Array.from(log.matchAll(/Step (\d+)\/1000 - Loss: ([\d.]+)/g),([,step,value],j)=>{
    assert.equal(+step,20*(j+1)); assert(Number.isFinite(+value)); return +value;
  });
  assert.equal(loss.length,50);
  const videos = Array.from({length:12},(_,k)=>{
    const f=`${dir}/samples/step_${String(Math.floor(k/2)*200).padStart(6,'0')}_${k%2+1}.mp4`;
    assert.equal(execFileSync('ffprobe',['-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=width,height,nb_read_frames','-of','csv=p=0',f],{encoding:'utf8'}).trim(),'512,320,25');
    const data = fs.readFileSync(f,'base64');
    if(k<2){if(!i) baseline[k]=data; else assert(data===baseline[k],`Baseline differs: ${name}`);}
    return data;
  });
  const params=log.match(/Trainable params count: ([\d,]+)/)[1];
  const peak=log.match(/Peak GPU memory: ([\d.]+)/)[1];
  const mb=(fs.statSync(`${dir}/checkpoints/lora_weights_step_01000.safetensors`).size/1e6).toFixed(2);
  console.log(name,job,rank,lr,params,peak,mb,loss.at(-1),videos.length);
  return {name,job,rank,lr,params,peak,mb,loss,videos};
});
const template=fs.readFileSync(`${__dirname}/ltx-template.html`,'utf8');
fs.writeFileSync(output,template.replace('/*RUNS*/',()=>JSON.stringify(runs)),{flag:'wx',mode:0o600});
