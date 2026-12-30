// lokale Dateiablage für Tests (nur localhost)
const http=require('http'),F={},H={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'};
http.createServer((q,s)=>{const C=[];q.on('data',c=>C.push(c)).on('end',()=>{const u=decodeURIComponent(q.url.split('?')[0]),b=Buffer.concat(C);
 if(q.method=='OPTIONS'){s.writeHead(200,H);return s.end()}
 if(u.includes('/object/sign/')){const k=u.split('/object/sign/')[1];if(q.method=='POST'){s.writeHead(200,{...H,'content-type':'application/json'});return s.end(JSON.stringify({signedURL:'/object/sign/'+encodeURI(k)+'?token=x'}))}s.writeHead(F[k]?200:404,{...H,'content-type':'application/pdf'});return s.end(F[k])}
 const k=u.split('/object/')[1],i=b.indexOf('%PDF'),j=b.lastIndexOf('\r\n--');F[k]=b.subarray(i,j);s.writeHead(200,{...H,'content-type':'application/json'});s.end(JSON.stringify({Key:k,Id:'1'}))})}).listen(9100,'127.0.0.1');
