// MIT · Grid Evidence Lab. One local, synchronous scorer call per held-out fold.
'use strict'
const fs = require('node:fs')
const grid = require(process.argv[2])
const { region, samples } = JSON.parse(fs.readFileSync(0, 'utf8'))
const input = samples.map(([hour, actual, forecast]) => ({
  region, t: new Date(hour * 3600000).toISOString().replace('.000Z', 'Z'),
  actual, forecast
}))
const checked = grid.inspect(input)
if (checked.issues.length) {
  console.log(JSON.stringify({ rejected: checked.issues.map(i => i.reason) }))
  process.exitCode = 0
} else {
  const clean = checked.byRegion.get(region)
  const { metrics } = grid.audit(clean)
  const peaks = []
  for (let i = 0; i < clean.length; i += 24) {
    const day = clean.slice(i, i + 24)
    if (day.length !== 24 || !day[0].t.endsWith('T00:00:00Z')) {
      throw Error('A fold must contain complete UTC days.')
    }
    const { actualPeak: a, forecastPeak: f } = grid.audit(day)
    // Ties have no unique peak pair. Use the same rule as the public exercise.
    const tied = day.filter(r => r.actual === a.actual).length !== 1 ||
                 day.filter(r => r.forecast === f.forecast).length !== 1
    peaks.push(tied ? null : [a.t, a.error, f.t, f.error])
  }
  console.log(JSON.stringify({ metrics, peaks }))
}
