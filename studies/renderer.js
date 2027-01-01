// Orthographic instanced drawing. Coordinates are in studs, including height.
function makeRenderer(surface) {
 const gl=surface.getContext('webgl2',{antialias:true,alpha:false,preserveDrawingBuffer:true})
 if(!gl) return null
 const vs=`#version 300 es
 layout(location=0) in vec3 position;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec3 base;
 layout(location=3) in vec3 extent;
 layout(location=4) in vec3 pigment;
 uniform mat3 view;
 uniform vec3 centre;
 uniform vec2 scale;
 uniform bool sun;
 out vec3 shade, N, local, size3, lightPosition;
 void main(){
   vec3 world=base+extent*position;
   local=position*extent; size3=extent;
   vec3 p=world-centre;
   lightPosition=vec3((p.x+.48*p.z)/82.,(p.y-.65*p.z)/82.,-p.z/35.);
   vec3 q=view*p;
   gl_Position=vec4(sun?lightPosition:vec3(q.xy*scale,-q.z/95.),1.);
   N=normal; shade=pigment;
 }`
 const fs=`#version 300 es
 precision highp float;
 in vec3 shade,N,local,size3,lightPosition;
 uniform highp sampler2DShadow depthMap;
 uniform bool sun,stud;
 out vec4 pixel;
 void main(){
   if(sun){pixel=vec4(1.);return;}
   vec3 v=lightPosition*.5+.5;
   float ao=0.;
   for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
     ao+=texture(depthMap,vec3(v.xy+vec2(float(x),float(y))*.00054,v.z-.00165));
   }
   vec3 light=normalize(vec3(-.48,.65,1.));
   float direct=max(0.,dot(N,light));
   vec3 lit=shade*(.67+.12*N.z+.30*direct*ao/9.);
   if(!stud){
     vec3 dist=min(local,size3-local)+abs(N)*100.;
     float edge=min(min(dist.x,dist.y),dist.z);
     float line=1.-smoothstep(.0,.045+fwidth(edge)*.64,edge);
     lit=mix(lit,lit*.72,line*.8);
     if(shade.b>shade.r+.08){
       lit+=.045*sin((gl_FragCoord.x-gl_FragCoord.y*.62)*.036);
     }
   }
   pixel=vec4(lit,1.);
 }`
 function shader(type,src){
   const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s)
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
   return s
 }
 const program=gl.createProgram()
 gl.attachShader(program,shader(gl.VERTEX_SHADER,vs))
 gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fs))
 gl.linkProgram(program)
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
 gl.useProgram(program)
 const u=key=>gl.getUniformLocation(program,key)
 const cube=[], peg=[]
 for(let k=0;k<3;k++)for(let side of [0,1]){
   for(let j of [0,1,2,2,1,3]){
     const p=[0,0,0],normal=[0,0,0]
     p[k]=side;normal[k]=side?1:-1;p[(k+1)%3]=j%2;p[(k+2)%3]=j>>1
     cube.push(...p,...normal)
   }
 }
 for(let i=0;i<12;i++){
   const point=(index,z,cap=false)=>{
     const t=index*Math.PI/6, x=Math.cos(t),y=Math.sin(t)
     peg.push(x*.5+.5,y*.5+.5,z,...(cap?[0,0,1]:[x,y,0]))
   }
   for(const j of [0,1,2,2,1,3])point(i+(j%2),j>>1)
   peg.push(.5,.5,1,0,0,1);point(i,1,true);point(i+1,1,true)
 }
 function mesh(verts){
   const vao=gl.createVertexArray();gl.bindVertexArray(vao)
   gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
   gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(verts),gl.STATIC_DRAW)
   const buf=gl.createBuffer()
   for(let i=0;i<5;i++){
     if(i===2)gl.bindBuffer(gl.ARRAY_BUFFER,buf)
     gl.enableVertexAttribArray(i)
     gl.vertexAttribPointer(i,3,gl.FLOAT,false,i<2?24:36,(i<2?i:i-2)*12)
     gl.vertexAttribDivisor(i,i<2?0:1)
   }
   let count=0
   return {
     set(data){count=data.length/9;gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(data),gl.DYNAMIC_DRAW)},
     draw(){gl.bindVertexArray(vao);gl.drawArraysInstanced(gl.TRIANGLES,0,verts.length/6,count)}
   }
 }
 const blocks=mesh(cube), studs=mesh(peg)
 const shadow=gl.createFramebuffer(),depth=gl.createTexture()
 gl.bindTexture(gl.TEXTURE_2D,depth)
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,2048,2048)
 for(const [key,val] of [[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],
    [gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],
    [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]]){
   gl.texParameteri(gl.TEXTURE_2D,key,val)
 }
 gl.bindFramebuffer(gl.FRAMEBUFFER,shadow)
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0)
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE)
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Shadow buffer')
 gl.enable(gl.DEPTH_TEST)
 let previous=''
 return function(parts,key,w,d,h,c,s,t,v,scale,W,H,showStuds){
   gl.uniform3f(u('centre'),w/2,d/2,h/2)
   gl.uniformMatrix3fv(u('view'),false,[c,s*t,-s*v,s,-c*t,c*v,0,v,t])
   gl.uniform2f(u('scale'),2*scale/W,2*scale/H)
   if(previous!==key){
     const bodies=[],dots=[],covered=new Set()
     const cell=(x,y,z)=>x+128*y+16384*z
     for(const [x,y,z,a,b] of parts)for(let i=x;i<x+a;i++)for(let j=y;j<y+b;j++)covered.add(cell(i,j,z))
     for(const [x,y,z,a,b,k,clr,id] of parts){
       const rgb=parseInt(palette[clr].slice(1),16)
       const col=[16,8,0].map(l=>((rgb>>l)&255)/255)
       bodies.push(x,y,z*.4,a,b,k*.4,...col)
       if(showStuds&&id!==87079&&id!=='3068b'){
         for(let i=x;i<x+a;i++)for(let j=y;j<y+b;j++){
           if(!covered.has(cell(i,j,z+k)))dots.push(i+.2,j+.2,(z+k)*.4,.6,.6,.22,...col)
         }
       }
     }
     blocks.set(bodies);studs.set(dots)
     gl.bindTexture(gl.TEXTURE_2D,null);gl.bindFramebuffer(gl.FRAMEBUFFER,shadow)
     gl.viewport(0,0,2048,2048);gl.clear(gl.DEPTH_BUFFER_BIT)
     gl.uniform1i(u('sun'),1);blocks.draw()
     gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindTexture(gl.TEXTURE_2D,depth)
     previous=key
   }
   gl.viewport(0,0,W,H);gl.clearColor(.904,.917,.88,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
   gl.uniform1i(u('sun'),0);gl.uniform1i(u('stud'),0);blocks.draw()
   if(showStuds){gl.uniform1i(u('stud'),1);studs.draw()}
 }
}
