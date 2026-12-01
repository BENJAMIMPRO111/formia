// Store large HTML/embedded assets outside the small localStorage quota.
let opening:Promise<IDBDatabase>|undefined;
function db(){if(!opening)opening=new Promise((resolve,reject)=>{const req=indexedDB.open('formia-projects',1);req.onupgradeneeded=()=>req.result.createObjectStore('state');req.onsuccess=()=>resolve(req.result);req.onerror=()=>{opening=undefined;reject(req.error)}});return opening}
export async function loadProjects<T>():Promise<T|undefined>{const d=await db();return new Promise((resolve,reject)=>{const tx=d.transaction('state','readonly'),r=tx.objectStore('state').get('projects');r.onsuccess=()=>resolve(r.result as T|undefined);r.onerror=()=>reject(r.error)})}
export async function saveProjects<T>(value:T):Promise<void>{const d=await db();return new Promise((resolve,reject)=>{const tx=d.transaction('state','readwrite');tx.objectStore('state').put(value,'projects');tx.oncomplete=()=>resolve();tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error)})}
