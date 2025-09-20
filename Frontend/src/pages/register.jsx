import React, {useState} from 'react'
import { register } from '../api'

export default function Register(){
  const [form, setForm] = useState({username:'', email:'', password:''})
  const [message, setMessage] = useState('')
  async function submit(e){
    e.preventDefault()
    const res = await register(form)
    setMessage(res.token ? 'Registered successfully!' : 'Error')
  }
  return (<div className="p-4">
    <h1>Register</h1>
    <form onSubmit={submit}>
      <input placeholder="Username" value={form.username} onChange={e=>setForm({...form,username:e.target.value})}/><br/>
      <input placeholder="Email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/><br/>
      <input type="password" placeholder="Password" value={form.password} onChange={e=>setForm({...form,password:e.target.value})}/><br/>
      <button type="submit">Register</button>
    </form>
    <p>{message}</p>
  </div>)
}