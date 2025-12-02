<template>
  <div id="app">
    <header class="header">
      <h1>📊 Trading Dashboard</h1>
    </header>

    <div class="container">
      <!-- Loading State -->
      <div v-if="loading" class="loading">
        <div class="spinner"></div>
        <p>Loading trading data...</p>
      </div>

      <!-- Dashboard Content -->
      <div v-else>
        <!-- Strategy Performance Cards -->
        <div class="grid grid-4">
          <div class="card">
            <div class="card-title">Total Signals</div>
            <div class="card-value">{{ strategyData?.total_signals || 0 }}</div>
          </div>
          
          <div class="card">
            <div class="card-title">Win Rate</div>
            <div class="card-value">{{ strategyData?.win_rate_percent || 0 }}%</div>
            <div class="card-change" :class="strategyData?.win_rate_percent > 50 ? 'positive' : 'negative'">
              {{ strategyData?.win_rate_percent > 50 ? '↑' : '↓' }} 
              {{ strategyData?.profitable_trades || 0 }}/{{ strategyData?.total_trades || 0 }} trades
            </div>
          </div>
          
          <div class="card">
            <div class="card-title">Total Return</div>
            <div class="card-value" :class="strategyData?.total_return_percent > 0 ? 'positive' : 'negative'">
              {{ strategyData?.total_return_percent > 0 ? '+' : '' }}{{ strategyData?.total_return_percent || 0 }}%
            </div>
          </div>
          
          <div class="card">
            <div class="card-title">Max Drawdown</div>
            <div class="card-value negative">
              {{ strategyData?.max_drawdown_percent || 0 }}%
            </div>
          </div>
        </div>

        <!-- Strategy Controls -->
        <div class="controls">
          <div class="control-group">
            <label>Short MA Period</label>
            <input type="number" v-model.number="shortPeriod" min="5" max="50">
          </div>
          
          <div class="control-group">
            <label>Long MA Period</label>
            <input type="number" v-model.number="longPeriod" min="20" max="200">
          </div>
          
          <button class="btn" @click="fetchStrategyPerformance" :disabled="loading">
            Update Strategy
          </button>
        </div>



        <!-- Data Table -->
        <div class="table-container">
          <h2 style="margin-bottom: 1rem;">Recent Data (Last 20 records)</h2>
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Open</th>
                <th>High</th>
                <th>Low</th>
                <th>Close</th>
                <th>Volume</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="record in recentData" :key="record.id">
                <td>{{ formatDate(record.datetime) }}</td>
                <td>{{ record.open }}</td>
                <td class="positive">{{ record.high }}</td>
                <td class="negative">{{ record.low }}</td>
                <td>{{ record.close }}</td>
                <td>{{ formatVolume(record.volume) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import axios from 'axios'

export default {
  name: 'App',
  setup() {
    const loading = ref(true)
    const ohlcvData = ref([])
    const strategyData = ref(null)
    const shortPeriod = ref(20)
    const longPeriod = ref(50)

    const API_BASE = '/api'

    // fetch OHLCV data
    const fetchData = async () => {
      try {
        const response = await axios.get(`${API_BASE}/data?limit=100`)
        ohlcvData.value = response.data
        return response.data
      } catch (error) {
        console.error('Error fetching data:', error)
        return []
      }
    }

    // fetch strategy performance
    const fetchStrategyPerformance = async () => {
      loading.value = true
      try {
        const response = await axios.get(
          `${API_BASE}/strategy/performance?short_period=${shortPeriod.value}&long_period=${longPeriod.value}`
        )
        strategyData.value = response.data
      } catch (error) {
        console.error('Error fetching strategy:', error)
      } finally {
        loading.value = false
      }
    }



    // format date
    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    // format volume
    const formatVolume = (volume) => {
      if (volume >= 1000000) {
        return (volume / 1000000).toFixed(2) + 'M'
      } else if (volume >= 1000) {
        return (volume / 1000).toFixed(2) + 'K'
      }
      return volume
    }

    // computed property for recent data
    const recentData = ref([])

    // initialize
    onMounted(async () => {
      const data = await fetchData()
      recentData.value = data.slice(-20).reverse()
      await fetchStrategyPerformance()
    })

    return {
      loading,
      ohlcvData,
      strategyData,
      shortPeriod,
      longPeriod,
      recentData,
      fetchStrategyPerformance,
      formatDate,
      formatVolume
    }
  }
}
</script>
