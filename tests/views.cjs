const assert = require('node:assert/strict')
const data = JSON.parse(require('node:fs').readFileSync(0,'utf8'))
const main = {}, nav = {}, start = {}, end = {}
let download
global.document = {
  querySelector: s => s === 'main' ? main : nav,
  getElementById: id => id === 'start' ? start : end,
  createElement: () => ({click(){download=this.download}})
}
global.window = {scrollTo(){}}
global.location = {hash:''}
global.fetch = async () => ({json:()=>data})
global.setTimeout = fn => fn()
require('../web/app.js')
function click(dataset,id){
  main.onclick({target:{closest:()=>({dataset,id})}})
}
setImmediate(()=>{
  assert.equal(main.innerHTML.match(/class="metric"/g).length,4)
  for(const page of ['sales','customers','delivery','sellers','insights']){
    location.hash='#'+page
    window.onhashchange()
    assert.match(main.innerHTML,/<h1>/)
    assert.doesNotMatch(main.innerHTML,/undefined|NaN/)
    if(page==='sales'){
      end.value='2'
      end.onchange()
      click({series:'1'})
      assert.equal(main.innerHTML.match(/class="dot"/g).length,3)
      assert.match(main.innerHTML,/2,546/)
    }
    if(['delivery','sellers'].includes(page)){
      click({state:'SP'})
      assert.match(main.innerHTML,/<td>SP<\/td>/)
      assert.doesNotMatch(main.innerHTML,/<td>SC<\/td>/)
      click({},'export')
      assert.equal(download.toLowerCase(),'olist-'+page+'.csv')
    }
  }
})
