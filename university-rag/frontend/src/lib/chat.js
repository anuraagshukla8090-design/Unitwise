import { supabase } from "./supabase"

// create new chat
export const createConversation = async (userId) => {
  const { data, error } = await supabase
    .from("conversations")
    .insert([{ user_id: userId, title: "New Chat" }])
    .select()
    .single()

  return { data, error }
}

// get all chats
export const getConversations = async () => {
  return await supabase
    .from("conversations")
    .select("*")
    .order("created_at", { ascending: false })
}

// get messages
export const getMessages = async (conversationId) => {
  return await supabase
    .from("messages")
    .select("*")
    .eq("conversation_id", conversationId)
    .order("created_at", { ascending: true })
}

// save message
export const saveMessage = async (conversationId, role, content) => {
  return await supabase.from("messages").insert([
    { conversation_id: conversationId, role, content }
  ])
}

// update title
export const updateTitle = async (id, title) => {
  return await supabase
    .from("conversations")
    .update({ title })
    .eq("id", id)
}