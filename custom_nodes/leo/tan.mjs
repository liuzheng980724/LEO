import * as T from 'three'
export function build(){
 const root=new T.Group(), head=new T.Group(), eyes=new T.Group(), closed=new T.Group(), jaw=new T.Group()
 root.name='Otori Tan';head.name='Head';eyes.name='Eyes';closed.name='Blink';jaw.name='Smile'
 root.add(head);head.position.y=5.23;head.add(eyes,closed,jaw)
 eyes.position.y=closed.position.y=-.107;jaw.position.set(0,-.397,.483)
 const mint=0x9cd1b9,shadow=0x7cafa9,inner=0xb4d8dc,ink=0x34292d,skin=0xffe5ca,navy=0x333955,white=0xfffaf2,blue=0x66bcec
 const mats=new Map()
 function mesh(p,c,g,x=0,y=0,z=0){
   if(!mats.has(c))mats.set(c,new T.MeshStandardMaterial({color:c,roughness:.87,side:T.DoubleSide}))
   let m=new T.Mesh(g,mats.get(c));m.position.set(x,y,z);p.add(m);return m
 }
 const sphere=new T.SphereGeometry(1,32,20)
 function ball(p,c,x,y,z,w,h,d){let m=mesh(p,c,sphere,x,y,z);m.scale.set(w,h,d);return m}
 function line(p,c,r,...pts){return mesh(p,c,new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(a=>new T.Vector3(...a))),24,r,8,false))}
 // Each section gives height, horizontal and depth radii, and the centre of the cross section.
 function loft(p,c,...rows){
   const pos=[],idx=[],n=36
   for(let i=0;i<rows.length;i++){
     let [y,w,d,x=0,z=0]=rows[i]
     for(let j=0;j<n;j++){
       let a=j*Math.PI*2/n,k=i*n+j,l=i*n+(j+1)%n
       pos.push(x+w*Math.cos(a),y,z+d*Math.sin(a))
       if(i)idx.push(k-n,k,l,l,l-n,k-n)
     }
   }
   let last=n*(rows.length-1)
   for(let i=1;i<n-1;i++)idx.push(0,i,i+1,last,last+i+1,last+i)
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals()
   return mesh(p,c,g)
 }
 loft(head,skin,[-.587,.035,.045,0,.27],[-.53,.21,.235,0,.16],[-.43,.371,.393,0,.076],[-.31,.48,.482,0,.044],[-.18,.536,.545],[-.04,.557,.554],[.23,.554,.543],[.48,.425,.413],[.6,.19,.18])
 ball(head,mint,0,.181,-.122,.635,.601,.57)
 ball(head,inner,0,-.181,-.31,.568,.632,.318)
 ball(head,ink,0,.152,-.702,.126,.113,.066)
 for(let i=-3;i<=3;i++){
   let x=i*.14
   loft(head,i%2?shadow:mint,[-.91+.055*Math.abs(i),.003,.005,x*1.48,-.69+Math.abs(x)*.45],[-.66,.13,.099,x*1.22,-.57+Math.abs(x)*.4],[-.34,.147,.16,x*1.16,-.479+Math.abs(x)*.46],[.08,.148,.14,x,-.435+Math.abs(x)*.39],[.33,.084,.08,x*.72,-.39])
 }
 for(let i=-1;i<=1;i++)loft(head,mint,[.18,.055,.04,i*.043,-.713],[.29,.062,.045,i*.072,-.754],[.437-.05*Math.abs(i),.001,.001,i*.149,-.8])
 for(let s of [-1,1]){
   ball(head,skin,.532*s,-.143,-.008,.112,.149,.081)
   ball(head,0xe8aa98,.561*s,-.142,.05,.061,.086,.022)
   // Curved temple locks with a split point near the shoulder
   loft(head,mint,[-.85,.002,.002,.434*s,.362],[-.7,.096,.075,.519*s,.335],[-.465,.151,.129,.577*s,.319],[-.236,.137,.154,.581*s,.325],[.04,.129,.155,.534*s,.337],[.333,.127,.141,.452*s,.34],[.545,.129,.111,.338*s,.295],[.695,.112,.095,.193*s,.171],[.763,.04,.039,.091*s,.036])
   loft(head,mint,[-.798,.001,.001,.676*s,.235],[-.564,.076,.079,.615*s,.257],[-.28,.086,.098,.614*s,.259],[.063,.055,.08,.581*s,.294])
   loft(head,mint,[.012,.003,.003,.39*s,.462],[.244,.107,.094,.339*s,.456],[.471,.137,.102,.277*s,.408],[.64,.144,.08,.19*s,.273],[.748,.068,.063,.115*s,.109])
   loft(head,mint,[-.009,.002,.003,.157*s,.578],[.152,.096,.084,.183*s,.532],[.39,.13,.094,.155*s,.487],[.593,.138,.071,.124*s,.344],[.729,.072,.067,.089*s,.155])
   line(head,ink,.011,[.121*s,.125,.618],[.244*s,.101,.593],[.368*s,.11,.537])
   line(head,0x53877c,.008,[.48*s,.368,-.443],[.407*s,.27,-.56],[.12*s,.19,-.698])
   const socket=new T.Group();eyes.add(socket);socket.position.set(.212*s,0,.492);socket.rotation.y=s*.394
   ball(socket,0xfff9ed,0,0,0,.16,.155,.035)
   ball(socket,ink,0,-.001,.024,.093,.136,.022)
   ball(socket,0x994537,0,-.013,.035,.079,.12,.02)
   ball(socket,0xd77b5d,0,-.081,.048,.061,.045,.01)
   ball(socket,0x512f2a,0,.018,.047,.057,.089,.018)
   ball(socket,white,-.038,.068,.066,.028,.024,.006)
   ball(socket,white,.04,-.075,.064,.012,.012,.004)
   line(socket,ink,.017,[-.145*s,.038,.021],[-.089*s,.128,.023],[.018*s,.157,.024],[.123*s,.104,.025],[.165*s,-.009,.022],[.19*s,.005,.018])
   line(closed,ink,.015,[.085*s,-.016,.553],[.225*s,.046,.514],[.365*s,-.01,.422])
   for(let i=0;i<3;i++)ball(head,0xf5b3a0,(.26+i*.032)*s,-.278,.46-i*.021,.008,.026,.009).rotation.z=-.4
 }
 loft(head,mint,[-.032,.001,.001,.034,.607],[.077,.098,.078,-.006,.581],[.259,.153,.099,-.046,.55],[.488,.167,.1,-.049,.44],[.657,.133,.092,-.046,.28],[.754,.073,.069,-.055,.103])
 for(let i=0;i<4;i++)ball(head,0xd8f3e3,-.123+i*.05,.439,.58,.019+i*.003,.032,.011)
 ball(head,0xe9b699,0,-.267,.538,.023,.019,.021)
 const lip=line(jaw,ink,.009,[-.093,.014,-.016],[-.057,-.004,-.004],[0,.003,0],[.057,-.004,-.004],[.093,.014,-.016])
 const mouth=ball(jaw,0x783c39,0,0,.006,.094,.064,.014)
 const tongue=ball(jaw,0xf79687,0,-.032,.017,.067,.026,.006)
 loft(root,skin,[4.14,.195,.19],[4.76,.153,.153])
 const olive=0xabb682,forest=0x587258,coal=0x50494c,cream=0xf6eedb
 const coat=loft(root,olive,[2.36,.489,.327],[2.44,.553,.352],[2.705,.588,.381],[3.166,.54,.349],[3.575,.555,.359],[4.021,.635,.331],[4.184,.562,.292],[4.285,.288,.225])
 // Wrap both chevrons over the curved coat, dipping toward the zipper.
 function band(bottom,top,color){
   const points=[],indices=[]
   for(let i=0;i<=80;i++){
     const a=i*Math.PI/40,c=Math.cos(a),d=Math.sin(a)
     for(let y of [bottom,top]){
       let h=y+.335*Math.abs(c)
       let w=.56+.16*Math.max(0,h-3.58),z=.367-.07*Math.max(0,h-3.58)
       points.push(c*w,h,z*d)
     }
     if(i){let k=2*i;indices.push(k-2,k-1,k,k,k-1,k+1)}
   }
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(points,3));g.setIndex(indices);g.computeVertexNormals();mesh(root,color,g)
 }
 band(3.015,3.096,forest);band(3.298,3.77,forest)
 loft(root,forest,[3.755,.592,.357],[4.034,.651,.342],[4.192,.565,.299],[4.31,.246,.243])
 loft(root,cream,[3.35,.006,.013,0,.37],[3.77,.142,.025,0,.349],[4.099,.24,.053,0,.295],[4.235,.216,.082,0,.207],[4.272,.163,.048,0,.163])
 line(root,0x545454,.014,[0,2.37,.333],[0,2.72,.388],[0,3.15,.369],[0,3.36,.383])
 ball(root,ink,0,3.307,.396,.024,.058,.015)
 for(let s of [-1,1]){
   const a=s*.242
   line(root,0x505843,.032,[0,3.36,.382],[s*.146,3.77,.376],[s*.272,4.124,.316],[s*.255,4.32,.146],[s*.18,4.35,-.188],[0,4.36,-.239])
   line(root,0x768356,.024,[s*.365,3.013,.27],[s*.414,2.847,.28],[s*.518,2.721,.177])
   loft(root,olive,[2.541,.148,.157,.945*s],[2.746,.159,.181,.916*s],[2.85,.227,.227,.887*s],[3.196,.24,.235,.828*s],[3.988,.228,.243,.563*s],[4.14,.161,.152,.466*s],[4.21,.074,.085,.397*s])
   loft(root,forest,[3.651,.238,.249,.676*s],[3.71,.239,.251,.656*s])
   loft(root,forest,[3.799,.237,.25,.626*s],[3.98,.236,.249,.565*s],[4.124,.167,.176,.47*s],[4.195,.091,.095,.407*s])
   ball(root,skin,.962*s,2.476,.017,.103,.158,.09)
   ball(root,skin,.892*s,2.491,.094,.043,.081,.042)
   loft(root,coal,[.162,.114,.121,a],[.56,.109,.128,a],[1.004,.151,.167,a],[1.39,.139,.155,a],[1.63,.147,.16,a],[2.415,.209,.219,a],[2.573,.222,.213,a])
   loft(root,cream,[.087,.198,.336,a,.104],[.185,.2,.336,a,.104],[.261,.187,.302,a,.093],[.309,.161,.206,a,.017],[.401,.138,.15,a])
   loft(root,0xd6cbb7,[.008,.201,.342,a,.106],[.116,.208,.344,a,.106])
 }
 function pose(open=0,blink=false,tilt=0,nod=0){
   eyes.visible=!blink;closed.visible=blink;head.rotation.set(nod,0,tilt)
   lip.visible=open<.08;mouth.visible=tongue.visible=!lip.visible
   jaw.scale.y=lip.visible?1:Math.max(.18,open)
 }
 pose()
 return {root,pose}
}
