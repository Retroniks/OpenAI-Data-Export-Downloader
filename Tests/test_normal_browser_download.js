const assert=require('node:assert/strict');const {rangeMeta,partName}=require('../Source/normal_browser_download.js');
assert.deepEqual(rangeMeta(206,'bytes 0-7/10','"x"',0,7),{total:10,etag:'"x"',length:8});
assert.equal(rangeMeta(206,'bytes 8-9/10','"x"',8,15,{total:10,etag:'"x"'}).length,2);
for(const args of [[200,'bytes 0-7/10','"x"',0,7],[206,'bytes 1-7/10','"x"',0,7],[206,'bytes 0-7/10','W/"x"',0,7],[206,'bytes 0-7/10','"y"',0,7,{total:10,etag:'"x"'}],[206,'bytes 0-7/11','"x"',0,7,{total:10,etag:'"x"'}]])assert.throws(()=>rangeMeta(...args));
assert.equal(partName(5,'a'.repeat(64)),'part-00000005-'+ 'a'.repeat(64)+'.bin');console.log('JS_RANGE_TEST=PASS cases=8');
