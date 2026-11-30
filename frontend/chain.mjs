const rows = [['Alice','Bob',500],['Bob','Charlie',200],['Charlie','David',100],['David','Alice',50]];
const encoder = new TextEncoder();
const hash = async bytes => new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
const pair = (a,b) => hash(new Uint8Array([...a,...b]));
export const hex = bytes => Array.from(bytes,b => b.toString(16).padStart(2,'0')).join('');
export const transactions = rows.map(([from,to,amount]) => ({from,to,amount,text:from+' transfers ₹'+amount+' to '+to+'.'}));
export async function makeChain(){
 const leaves = await Promise.all(transactions.map(t=>hash(encoder.encode(t.text))));
 const branches = await Promise.all([pair(leaves[0],leaves[1]),pair(leaves[2],leaves[3])]);
 const root = hex(await pair(...branches));
 const blockHash = async fields => hex(await hash(encoder.encode(JSON.stringify(fields))));
 const genesis = await blockHash([0,'00'.repeat(32),hex(await hash(encoder.encode('Genesis block')))]);
 return {leaves,branches,root,genesis,block:await blockHash([1,genesis,root])};
}
export async function verify(data,index,text){
 const leaf = await hash(encoder.encode(text));
 const sibling=data.leaves[index^1];
 const branch=index%2 ? await pair(sibling,leaf) : await pair(leaf,sibling);
 const other=data.branches[1-(index>>1)];
 return hex(index<2 ? await pair(branch,other) : await pair(other,branch))===data.root;
}
