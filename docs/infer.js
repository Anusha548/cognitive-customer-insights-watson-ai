function infer(x){
 const z=(a,p)=>a.map((v,i)=>(v-p.mean[i])/p.scale[i])
 const linear=(a,p)=>z(a,p).map((v,i)=>v*p.weights[i])
 const sum=a=>a.reduce((u,v)=>u+v,0)
 const distances=M.centers.map(c=>sum(z(x,M.seg).map((v,i)=>(v-c[i])**2)))
 const segment=distances.indexOf(Math.min(...distances))
 const value=Math.max(0,M.cltv.bias+sum(linear(x,M.cltv)))
 const terms=linear([x[4],x[3],x[2]],M.review)
 const score=1/(1+Math.exp(-M.review.bias-sum(terms)))
 return {segment,value,terms,score,priority:score>=M.threshold?'Higher':'Standard'}
}
