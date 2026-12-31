import * as T from 'three'
import {GLTFLoader} from './loader.mjs'

const canvas=document.querySelector('canvas'), loading=document.querySelector('#loading')
const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,2))
const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.01,40)
const root=new T.Group(),head=new T.Group()
scene.add(root)
root.add(head)
head.position.y=(982-178)/600
let full=false,angle=0,drag=null,aperture=0
const mouth={value:0},blink={value:0}

// The fitted GLB uses an unlit atlas. Add expressions in the head's local
// coordinates, so they follow the surface when the camera moves.
function facialMaterial(mesh){
 const material=mesh.material.clone()
 mesh.material=material
 material.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,{mouth,blink})
  shader.vertexShader='varying vec3 localFace;\n'+shader.vertexShader.replace('#include <begin_vertex>',
   '#include <begin_vertex>\nlocalFace=vec3(position.x*600.,982.-position.y*600.,position.z*600.);')
  shader.fragmentShader='uniform float mouth,blink; varying vec3 localFace;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
   #include <map_fragment>
   vec2 pt=localFace.xy;
   if(localFace.z>25.){
    vec3 skin=vec3(.96,.758,.602);
    vec2 e=vec2(abs(pt.x)-23.,pt.y-129.);
    if(blink>.5 && abs(e.x)<22. && abs(e.y)<22.){
     float edge=(1.-smoothstep(16.,21.,abs(e.x)))*(1.-smoothstep(15.,21.,abs(e.y)));
     float lid=(1.-smoothstep(.65,1.65,abs(e.y-3.+.027*e.x*e.x)))*(1.-smoothstep(13.,16.,abs(e.x)));
     diffuseColor.rgb=mix(diffuseColor.rgb,mix(skin,vec3(.065,.036,.027),lid),edge);
    }
    if(mouth>.03 && abs(pt.x)<14. && abs(pt.y-166.)<13.){
     vec2 uv=vec2(pt.x/10.,(pt.y-165.-mouth*2.)/(1.3+mouth*7.6));
     float edge=1.-smoothstep(.87,1.08,length(uv));
     vec3 inside=mix(vec3(.18,.04,.036),vec3(.77,.255,.2),smoothstep(.03,.32,uv.y));
     inside=mix(inside,vec3(.09,.029,.024),smoothstep(.75,.96,length(uv)));
     diffuseColor.rgb=mix(diffuseColor.rgb,inside,edge*smoothstep(.03,.15,mouth));
    }
   }`)
 }
}
function fit(){
 const w=canvas.clientWidth,h=canvas.clientHeight,k=w/h,r=Math.max(full?518:184,(full?242:133)/k)/600
 renderer.setSize(w,h,false)
 // Align the feet with the aisle in the full-body shot, allowing for cover cropping.
 const room=canvas.parentElement
 const width=Math.max(w+6,(h+6)*896/576)
 const aisle=Number(room.dataset.aisle||.265)
 const shift=full?Math.sign(.5-aisle)*Math.min(.21*w,Math.max(0,w*.5-114*h/518-10),Math.abs(.5-aisle)*width):0
 const offset=full&&width>w+6?Math.max(0,Math.min(1,(aisle*width-w*.5+shift-3)/(width-w-6))):.5
 room.style.setProperty('--crop',offset*100+'%')
 room.style.setProperty('--foot',w*.5-shift+'px')
 camera.position.set(shift*2*r/h,(982-(full?504:184))/600,4)
 Object.assign(camera,{top:r,bottom:-r,left:-r*k,right:r*k})
 camera.updateProjectionMatrix()
}
const background=document.querySelector('#classroom')
function setRoom(){
 const room=canvas.parentElement,spring=background.value==='spring'
 const file=spring?'LEO-classroom-spring.png':'LEO-classroom.png'
 room.style.setProperty('--classroom',`url("/view?filename=${file}&type=input")`)
 room.dataset.aisle=spring?'.695':'.265'
 fit()
}
background.onchange=()=>{
 setRoom()
 try{localStorage.setItem('leo.classroom',background.value)}catch{}
}
try{if(localStorage.getItem('leo.classroom')==='summer')background.value='summer'}catch{}
new ResizeObserver(fit).observe(canvas);setRoom()
canvas.onpointerdown=e=>{drag=e.clientX;canvas.setPointerCapture(e.pointerId)}
canvas.onpointermove=e=>{if(drag!==null){angle+=(e.clientX-drag)*.012;drag=e.clientX}}
canvas.onlostpointercapture=()=>drag=null
for(const b of document.querySelectorAll('[data-view]')) b.onclick=()=>{
 if(b.dataset.view==='zoom'){full=!full;canvas.parentElement.classList.toggle("full",full);b.textContent=full?'近景':'全身';fit()}
 else angle=Number(b.dataset.view)*Math.PI/180
}
try{
 const {scene:model}=await new GLTFLoader().loadAsync(document.querySelector('a[download]').href)
 const face=model.getObjectByName('Head')
 if(!face?.isMesh)throw Error('GLB 缺少头部网格')
 facialMaterial(face)
 for(const mesh of [...model.children]){
  if(/^(Head|Bob|Temple|Ear|Tip|Nape|Bangs|Forelock|Tie|Tuft|Ponytail)/.test(mesh.name)){
   mesh.position.y-=head.position.y
   head.add(mesh)
  }else root.add(mesh)
 }
 window.drawTan=(open,closed,tilt,nod,t)=>{
  aperture+=(open-aperture)*.42
  mouth.value=aperture
  blink.value=closed?1:0
  head.rotation.set(nod,0,tilt)
  root.rotation.y=angle
  root.position.y=.0025*Math.sin(2*t)
  renderer.render(scene,camera)
 }
 loading.hidden=true
}catch(error){
 loading.textContent='三维模型加载失败，请刷新页面'
 console.error(error)
}
