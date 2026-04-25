import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { signUp } from "../lib/auth"
import React from "react"

export default function SignupPage() {
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const navigate = useNavigate()

  const handleSignup = async (e) => {
    e.preventDefault()

    const { error } = await signUp(email, password)

    if (error) {
      alert(error.message)
    } else {
      alert("Signup successful! Now login.")
      navigate("/")
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center">
      <form onSubmit={handleSignup} className="space-y-4 w-80">
        <h2 className="text-xl font-bold">Create Account</h2>

        <input
          type="email"
          placeholder="Email"
          onChange={(e) => setEmail(e.target.value)}
          className="w-full border p-2"
        />

        <input
          type="password"
          placeholder="Password"
          onChange={(e) => setPassword(e.target.value)}
          className="w-full border p-2"
        />

        <button className="w-full bg-black text-white p-2">
          Sign Up
        </button>
      </form>
    </div>
  )
}