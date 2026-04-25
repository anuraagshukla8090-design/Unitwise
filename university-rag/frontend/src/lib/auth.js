import { supabase } from "./supabase"

export const signIn = (email, password) =>
  supabase.auth.signInWithPassword({ email, password })

export const signUp = (email, password) =>
  supabase.auth.signUp({ email, password })

export const getUser = async () => {
  const { data } = await supabase.auth.getUser()
  return data.user
}