import React, { useEffect, useState } from "react"
import { listDatasets, createDataset, chat } from "./api"
import type { Dataset, ChatResponse } from "./types"

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16, marginBottom: 16 }}>
      <h2 style={{ marginTop: 0 }}>{title}</h2>
      {children}
    </section>
  )
}

export default function App() {
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const [newName, setNewName] = useState("")
  const [newDesc, setNewDesc] = useState("")
  const [newFile, setNewFile] = useState<File | null>(null)

  const [selectedDataset, setSelectedDataset] = useState<string>("")
  const [question, setQuestion] = useState("")
  const [answer, setAnswer] = useState<ChatResponse | null>(null)
  const [chatLoading, setChatLoading] = useState(false)

  const refresh = async () => {
    setLoading(true)
    setError(null)
    try {
      const ds = await listDatasets()
      setDatasets(ds)
      if (!selectedDataset && ds.length) setSelectedDataset(ds[0].id)
    } catch (e: any) {
      setError(e.message || String(e))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { refresh() }, [])

  const onCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newName || !newFile) {
      setError("Please provide a name and a file.")
      return
    }
    setError(null)
    setLoading(true)
    try {
      const ds = await createDataset(newName, newFile, newDesc || undefined)
      setNewName("")
      setNewDesc("")
      setNewFile(null)
      await refresh()
      alert(`Dataset created: ${ds.name}`)
    } catch (e: any) {
      setError(e.message || String(e))
    } finally {
      setLoading(false)
    }
  }

  const onAsk = async () => {
    if (!selectedDataset || !question) return
    setChatLoading(true)
    setAnswer(null)
    setError(null)
    try {
      const res = await chat(selectedDataset, question, 5)
      setAnswer(res)
    } catch (e: any) {
      setError(e.message || String(e))
    } finally {
      setChatLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 960, margin: "0 auto", padding: 24, fontFamily: "system-ui, sans-serif" }}>
      <h1>RAG Chatbot Maker</h1>
      <p style={{ color: "#555" }}>
        Backend: {import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"} | Auth via X-API-Key
      </p>

      {error && <div style={{ background: "#fee", border: "1px solid #f99", padding: 12, marginBottom: 12 }}>{error}</div>}

      <Section title="Datasets">
        <button onClick={refresh} disabled={loading}>{loading ? "Loading..." : "Refresh"}</button>
        <ul>
          {datasets.map(d => (
            <li key={d.id}>
              <strong>{d.name}</strong> — {d.file_name} — <em>{d.status}</em> — {new Date(d.created_at).toLocaleString()}
            </li>
          ))}
          {!datasets.length && <li>No datasets yet.</li>}
        </ul>
      </Section>

      <Section title="New Dataset">
        <form onSubmit={onCreate}>
          <div style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "center" }}>
            <input type="text" placeholder="Dataset name" value={newName} onChange={e => setNewName(e.target.value)} />
            <input type="text" placeholder="Description (optional)" value={newDesc} onChange={e => setNewDesc(e.target.value)} />
            <input type="file" accept=".txt,.csv,.json" onChange={e => setNewFile(e.target.files?.[0] || null)} />
            <button type="submit" disabled={loading || !newName || !newFile}>
              {loading ? "Creating..." : "Create"}
            </button>
          </div>
          <p style={{ color: "#666" }}>Supported: .txt, .csv, .json</p>
        </form>
      </Section>

      <Section title="Chat">
        <div style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
          <select value={selectedDataset} onChange={e => setSelectedDataset(e.target.value)}>
            <option value="" disabled>Select dataset</option>
            {datasets.map(d => (
              <option key={d.id} value={d.id} disabled={d.status !== "ready"}>
                {d.name} {d.status !== "ready" ? `(${d.status})` : ""}
              </option>
            ))}
          </select>
          <input
            type="text"
            placeholder="Ask a question..."
            value={question}
            onChange={e => setQuestion(e.target.value)}
            style={{ flex: 1, minWidth: 240 }}
          />
          <button onClick={onAsk} disabled={chatLoading || !selectedDataset || !question}>
            {chatLoading ? "Asking..." : "Ask"}
          </button>
        </div>

        {answer && (
          <div style={{ marginTop: 16 }}>
            <h3>Answer</h3>
            <div style={{ whiteSpace: "pre-wrap", background: "#f8f8f8", padding: 12, borderRadius: 6 }}>{answer.answer}</div>
            {!!answer.sources?.length && (
              <>
                <h4>Sources</h4>
                <ul>
                  {answer.sources.map((s, i) => (
                    <li key={i}>{s.source} — chunk {s.chunk_id}</li>
                  ))}
                </ul>
              </>
            )}
          </div>
        )}
      </Section>
    </div>
  )
}