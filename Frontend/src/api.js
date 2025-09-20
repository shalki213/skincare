const API_ROOT = import.meta.env.VITE_API_ROOT || 'http://localhost:8000/api'

export async function register(data){
  const res = await fetch(`${API_ROOT}/register`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)})
  return res.json()
}

export async function login(data){
  const res = await fetch(`${API_ROOT}/login`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)})
  return res.json()
}

export async function listProducts(){
  const res = await fetch(`${API_ROOT}/products`)
  return res.json()
}

export async function addToCart(token, item){
  const res = await fetch(`${API_ROOT}/cart`, {method:'POST', headers:{'Content-Type':'application/json','Authorization':'Bearer '+token}, body:JSON.stringify(item)})
  return res.json()
}

export async function viewCart(token){
  const res = await fetch(`${API_ROOT}/cart`, {headers:{'Authorization':'Bearer '+token}})
  return res.json()
}

export async function checkout(token, phone){
  const res = await fetch(`${API_ROOT}/checkout`, {method:'POST', headers:{'Content-Type':'application/json','Authorization':'Bearer '+token}, body:JSON.stringify({phone_number: phone})})
  return res.json()
}