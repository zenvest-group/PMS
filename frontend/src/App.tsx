import ChannelManager from './components/ChannelManager'

export default function App() {
  return (
    <div className="min-h-screen bg-base-200">
      <div className="navbar bg-base-100 shadow">
        <div className="flex-1 px-2 text-xl font-semibold">Channel Manager</div>
      </div>
      <main className="p-4 container mx-auto">
        <ChannelManager />
      </main>
    </div>
  )
}