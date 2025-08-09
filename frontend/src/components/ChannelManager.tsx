import { useEffect, useMemo, useState } from 'react'
import axios from 'axios'

interface Booking {
  id: number
  ota: string
  ota_reservation_id: string
  guest_name: string
  check_in: string
  check_out: string
  room_id: string
  total_price: number
  currency: string
  status: string
}

export default function ChannelManager() {
  const [bookings, setBookings] = useState<Booking[]>([])
  const [loading, setLoading] = useState(false)
  const [syncing, setSyncing] = useState(false)
  const [roomId, setRoomId] = useState('standard-room')
  const [basePrice, setBasePrice] = useState(100)
  const [seasonCoeff, setSeasonCoeff] = useState(1)
  const [message, setMessage] = useState('')

  const otaStatus = useMemo(() => {
    const status: Record<string, number> = {}
    bookings.forEach(b => { status[b.ota] = (status[b.ota] || 0) + 1 })
    return status
  }, [bookings])

  const fetchBookings = async () => {
    setLoading(true)
    try {
      const { data } = await axios.get('/api/bookings')
      setBookings(data)
    } catch (e) {
      // offline ok
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchBookings()
  }, [])

  const doSync = async () => {
    setSyncing(true)
    setMessage('')
    try {
      await axios.post('/api/sync')
      await fetchBookings()
      setMessage('Sync completed')
    } catch (e: any) {
      setMessage('Sync failed')
    } finally {
      setSyncing(false)
    }
  }

  const applyRates = async () => {
    setMessage('')
    try {
      const { data } = await axios.post('/api/rates/apply', {
        room_id: roomId,
        base_price: Number(basePrice),
        season_coefficient: Number(seasonCoeff),
        currency: 'EUR'
      })
      setMessage(`Rates applied to ${data.provider}: ${data.applied_price}`)
    } catch (e: any) {
      setMessage('Failed to apply rates')
    }
  }

  return (
    <div className="space-y-6">
      <div className="card bg-base-100 shadow">
        <div className="card-body">
          <div className="flex flex-col md:flex-row gap-2 items-start md:items-end">
            <button className={`btn btn-primary ${syncing ? 'loading' : ''}`} onClick={doSync} disabled={syncing}>Manual Sync</button>
            <div className="text-sm opacity-70">OTA status: {Object.keys(otaStatus).length === 0 ? '—' : Object.entries(otaStatus).map(([k,v]) => `${k}: ${v}`).join(' | ')}</div>
          </div>
          {message && <div className="alert alert-info mt-2">{message}</div>}
          <div className="overflow-x-auto mt-4">
            <table className="table table-zebra w-full">
              <thead>
                <tr>
                  <th>OTA</th>
                  <th>Reservation</th>
                  <th>Guest</th>
                  <th>Room</th>
                  <th>Check in</th>
                  <th>Check out</th>
                  <th>Total</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr><td colSpan={8}>Loading…</td></tr>
                ) : bookings.length === 0 ? (
                  <tr><td colSpan={8}>No bookings</td></tr>
                ) : bookings.map(b => (
                  <tr key={`${b.ota}-${b.ota_reservation_id}`}>
                    <td className="capitalize">{b.ota}</td>
                    <td>{b.ota_reservation_id}</td>
                    <td>{b.guest_name}</td>
                    <td>{b.room_id}</td>
                    <td>{new Date(b.check_in).toLocaleDateString()}</td>
                    <td>{new Date(b.check_out).toLocaleDateString()}</td>
                    <td>{b.total_price} {b.currency}</td>
                    <td className="capitalize">{b.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="card bg-base-100 shadow">
        <div className="card-body">
          <h2 className="card-title">Rates</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <label className="form-control">
              <span className="label-text">Room ID</span>
              <input className="input input-bordered" value={roomId} onChange={e => setRoomId(e.target.value)} />
            </label>
            <label className="form-control">
              <span className="label-text">Base price</span>
              <input type="number" className="input input-bordered" value={basePrice} onChange={e => setBasePrice(Number(e.target.value))} />
            </label>
            <label className="form-control">
              <span className="label-text">Season coefficient</span>
              <input type="number" step="0.01" className="input input-bordered" value={seasonCoeff} onChange={e => setSeasonCoeff(Number(e.target.value))} />
            </label>
            <div className="flex items-end">
              <button className="btn btn-secondary" onClick={applyRates}>Apply to Booking</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}