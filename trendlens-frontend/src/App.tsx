import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { TrendingUp, RefreshCw, Calendar, BarChart3, ExternalLink, Lightbulb } from 'lucide-react'

interface Insight {
  title: string
  description: string
  industry: string
  trend_keywords: string[]
  actionable_recommendation: string
  confidence_score: number
  supporting_articles: string[]
  generated_date: string
}

interface DailyInsights {
  date: string
  insights: Insight[]
  total_articles_processed: number
  trends_identified: number
}

interface Stats {
  total_insights_days: number
  latest_articles_count: number
  latest_trends_count: number
  last_update: string
}

function App() {
  const [dailyInsights, setDailyInsights] = useState<DailyInsights | null>(null)
  const [stats, setStats] = useState<Stats | null>(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

  const fetchData = async () => {
    try {
      setError(null)
      
      const [insightsResponse, statsResponse] = await Promise.all([
        fetch(`${API_URL}/insights/today`),
        fetch(`${API_URL}/stats`)
      ])

      if (!insightsResponse.ok) {
        throw new Error(`Failed to fetch insights: ${insightsResponse.status}`)
      }
      if (!statsResponse.ok) {
        throw new Error(`Failed to fetch stats: ${statsResponse.status}`)
      }

      const insightsData = await insightsResponse.json()
      const statsData = await statsResponse.json()

      setDailyInsights(insightsData)
      setStats(statsData)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  const handleRefresh = async () => {
    setRefreshing(true)
    try {
      await fetch(`${API_URL}/insights/generate`, { method: 'POST' })
      await fetchData()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to refresh insights')
      setRefreshing(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const getIndustryColor = (industry: string) => {
    switch (industry) {
      case 'hospitality': return 'bg-blue-100 text-blue-800'
      case 'healthcare': return 'bg-green-100 text-green-800'
      case 'recruitment': return 'bg-purple-100 text-purple-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    })
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="h-8 w-8 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">Loading TrendLens insights...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-bold text-gray-900 flex items-center gap-3">
                <TrendingUp className="h-10 w-10 text-blue-600" />
                TrendLens
              </h1>
              <p className="text-gray-600 mt-2">
                Daily trend analysis for hospitality, healthcare, and recruitment industries
              </p>
            </div>
            <Button 
              onClick={handleRefresh} 
              disabled={refreshing}
              className="flex items-center gap-2"
            >
              <RefreshCw className={`h-4 w-4 ${refreshing ? 'animate-spin' : ''}`} />
              {refreshing ? 'Refreshing...' : 'Refresh Insights'}
            </Button>
          </div>
        </div>

        {error && (
          <Alert className="mb-6 border-red-200 bg-red-50">
            <AlertDescription className="text-red-800">
              {error}
            </AlertDescription>
          </Alert>
        )}

        {/* Stats Cards */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Articles Processed</CardTitle>
                <BarChart3 className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.latest_articles_count}</div>
                <p className="text-xs text-muted-foreground">Latest batch</p>
              </CardContent>
            </Card>
            
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Trends Identified</CardTitle>
                <TrendingUp className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.latest_trends_count}</div>
                <p className="text-xs text-muted-foreground">Current analysis</p>
              </CardContent>
            </Card>
            
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Insights Generated</CardTitle>
                <Lightbulb className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{dailyInsights?.insights.length || 0}</div>
                <p className="text-xs text-muted-foreground">Today</p>
              </CardContent>
            </Card>
            
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Days Active</CardTitle>
                <Calendar className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.total_insights_days}</div>
                <p className="text-xs text-muted-foreground">Total</p>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Daily Insights */}
        {dailyInsights && (
          <Card className="mb-8">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Calendar className="h-5 w-5" />
                Daily Insights - {formatDate(dailyInsights.date)}
              </CardTitle>
              <CardDescription>
                {dailyInsights.insights.length} actionable insights generated from {dailyInsights.total_articles_processed} articles
              </CardDescription>
            </CardHeader>
            <CardContent>
              {dailyInsights.insights.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                  <Lightbulb className="h-12 w-12 mx-auto mb-4 opacity-50" />
                  <p>No insights generated yet today.</p>
                  <p className="text-sm">Try refreshing to generate new insights.</p>
                </div>
              ) : (
                <div className="space-y-6">
                  {dailyInsights.insights.map((insight, index) => (
                    <div key={index} className="border rounded-lg p-6 bg-white">
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex-1">
                          <h3 className="text-xl font-semibold text-gray-900 mb-2">
                            {insight.title}
                          </h3>
                          <div className="flex items-center gap-2 mb-3">
                            <Badge className={getIndustryColor(insight.industry)}>
                              {insight.industry.charAt(0).toUpperCase() + insight.industry.slice(1)}
                            </Badge>
                            <div className="flex gap-1">
                              {insight.trend_keywords.map((keyword, i) => (
                                <Badge key={i} variant="outline" className="text-xs">
                                  {keyword}
                                </Badge>
                              ))}
                            </div>
                          </div>
                        </div>
                        <div className="text-right">
                          <div className="text-sm text-gray-500">Confidence</div>
                          <div className="text-lg font-semibold text-blue-600">
                            {Math.round(insight.confidence_score * 100)}%
                          </div>
                        </div>
                      </div>
                      
                      <p className="text-gray-700 mb-4">{insight.description}</p>
                      
                      <Separator className="my-4" />
                      
                      <div className="mb-4">
                        <h4 className="font-semibold text-gray-900 mb-2">Actionable Recommendation</h4>
                        <p className="text-gray-700 bg-blue-50 p-3 rounded-md">
                          {insight.actionable_recommendation}
                        </p>
                      </div>
                      
                      {insight.supporting_articles.length > 0 && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-2">Supporting Articles</h4>
                          <div className="space-y-2">
                            {insight.supporting_articles.slice(0, 3).map((url, i) => (
                              <a
                                key={i}
                                href={url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="flex items-center gap-2 text-blue-600 hover:text-blue-800 text-sm"
                              >
                                <ExternalLink className="h-3 w-3" />
                                {url.length > 60 ? `${url.substring(0, 60)}...` : url}
                              </a>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Footer */}
        <div className="text-center text-gray-500 text-sm">
          <p>TrendLens - Automated trend analysis for industry professionals</p>
          {stats && (
            <p className="mt-1">
              Last updated: {new Date(stats.last_update).toLocaleString()}
            </p>
          )}
        </div>
      </div>
    </div>
  )
}

export default App
