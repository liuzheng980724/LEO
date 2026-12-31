import {build} from './custom_nodes/leo/tan.mjs'
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
import {writeFileSync} from 'node:fs'
globalThis.FileReader=class {
 async readAsArrayBuffer(blob){this.result=await blob.arrayBuffer();this.onloadend()}
}
const {root}=build()
const glb=await new GLTFExporter().parseAsync(root,{binary:true})
writeFileSync('Tan.glb',new Uint8Array(glb))
