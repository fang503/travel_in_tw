import { useEffect } from 'react'

function App() {
  useEffect(() => {
    window.location.replace('/stitch/login.html')
  }, [])

  return (
    <main className="redirect-shell">
      <p>正在进入 Stitch 设计稿页面...</p>
    </main>
  )
}

export default App
