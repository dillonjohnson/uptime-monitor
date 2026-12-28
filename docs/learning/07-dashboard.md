# 7 · A dashboard you can believe

[Learning plan](README.md) · [Monday timeline](01-design.md)

**Skill** · Use React and TypeScript to show what happened, what is known
now and where the evidence runs out. A measurement taken every minute
and one taken every hour can tell very different stories about the same day.

## First sitting

Sketch two Mondays before opening an editor. On the first, draw the
incident from milestone 1. On the second, the monitor stopped for the same
period. Describe what each picture lets you conclude. Give the sketch to
a reader without explaining it, or come back to it cold next session.
When was the site last checked, what needs attention now and which claims
would you hesitate to make?

## Build on it

1. **Data meaning.** Draw another week with the same underlying outage
   and twice as many checks. Which visual would imply the problem doubled?
   Whose Monday is it near midnight? Explain how the choice of time zone,
   interval and missing observations changes the trend.
2. **UI state.** Distinguish a brand-new site, an empty date range, stale
   data, a request in flight and a failed request. Which describe the
   site, and which describe the viewer's access to evidence? Sketch two
   screen combinations that would contradict each other. Which could your
   TypeScript types rule out?
3. **Interaction.** Follow a user from adding a site through seeing the
   first observation, changing its schedule and reading history. Switch
   sites while the previous view is still loading. What should an old
   response be allowed to change? Repeat the reasoning after sign-out.
4. **Accessibility.** Operate the view by keyboard, then take color away.
   Can a reader still find the current status, time, duration and gap in
   the series? How could someone who can't see the plot learn the same thing?

## Show the reviewer

Try to find a recurring Monday problem among several weeks of synthetic
history, including one week with sparse coverage. An AI reviewer can do
this with just the synthetic screen. Pick the first misleading inference
or the least certain conclusion. Trace it back to the presentation, the
API or the available observations. Change one thing and try again.

**Stretch** · Two sources disagree about whether the same application
needs attention. What would a reader need to see before trusting either?
Keep the implementation to the v1 monitor.

**Read when needed** · Relate one contradictory screen to [React state
structure](https://react.dev/learn/choosing-the-state-structure) and
[TypeScript narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html).
Use [W3C guidance on complex images](https://www.w3.org/WAI/tutorials/images/complex/)
to critique your chart.
