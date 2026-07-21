'use client'

import { Check } from 'lucide-react'
import { useEffect, useState } from 'react'
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion'
import type { GenerationPhase, PhaseAgent, WorkflowKind } from '@/lib/types'

type StepMetric = 'sources' | 'chars'

type StepDef = {
  agent: PhaseAgent
  role: string
  det?: boolean
  activeLabel: string
  doneLabel: string
  subs?: string[]
  inputs?: string[]
  metric?: StepMetric
}

function buildSteps(workflow: WorkflowKind | null): StepDef[] {
  const rewrite = workflow === 'improve_existing'
  return [
    {
      agent: 'main',
      role: 'MAIN · 進行管理',
      det: true,
      activeLabel: rewrite ? '入力と改善方針を確定' : 'ブリーフと構成を確定',
      doneLabel: rewrite ? '方針を確定' : '構成を確定',
    },
    {
      agent: 'knowledge',
      role: 'KNOWLEDGE · 根拠グラウンディング',
      activeLabel: '根拠・出典を収集',
      doneLabel: '出典を収集',
      subs: [
        rewrite ? '改善向けクエリでコーパスを検索' : 'コーパスから関連記事を検索',
        '必要に応じて Web を検索',
        '各出典の公開状況を判定',
      ],
      metric: 'sources',
    },
    {
      agent: 'content',
      role: 'CONTENT · 執筆',
      activeLabel: rewrite ? '改善版を生成' : '本文を生成',
      doneLabel: rewrite ? '改善版が完成' : '記事が完成',
      inputs: rewrite ? ['既存本文', 'Analysis 統計', 'Style 文体'] : ['Analysis 統計', 'Style 文体', '関連記事'],
      metric: 'chars',
    },
  ]
}

function useElapsedTicker(active: boolean): number {
  const [, setTick] = useState(0)
  useEffect(() => {
    if (!active) return
    const id = setInterval(() => setTick((t) => t + 1), 100)
    return () => clearInterval(id)
  }, [active])
  return typeof performance !== 'undefined' ? performance.now() : 0
}

function fmtSeconds(ms: number): string {
  return `${Math.max(0, ms / 1000).toFixed(1)}s`
}

function metricText(step: StepDef, phase: GenerationPhase): string {
  if (step.metric === 'sources') return `${phase.meta?.sources ?? 0} 件の出典`
  if (step.metric === 'chars') return `約 ${(phase.meta?.chars ?? 0).toLocaleString('ja-JP')} 字`
  return '完了'
}

interface GenerationTimelineProps {
  phases: GenerationPhase[]
  workflow: WorkflowKind | null
}

export function GenerationTimeline({ phases, workflow }: GenerationTimelineProps) {
  const reduce = usePrefersReducedMotion()

  const steps = buildSteps(workflow)
  const eventOf = (agent: PhaseAgent, state: 'active' | 'done') =>
    phases.find((p) => p.agent === agent && p.state === state)
  const stateOf = (agent: PhaseAgent): 'pending' | 'active' | 'done' =>
    eventOf(agent, 'done') ? 'done' : eventOf(agent, 'active') ? 'active' : 'pending'

  const allDone = phases.length > 0 && steps.every((s) => stateOf(s.agent) === 'done')
  // Keep the live seconds ticking only while running and only when motion is allowed.
  const now = useElapsedTicker(!reduce && phases.length > 0 && !allDone)

  if (phases.length === 0) {
    return (
      <div className="flex flex-col gap-3 py-6">
        <div className="text-xs text-ink-muted">準備しています…</div>
        <div className="h-1 w-full overflow-hidden rounded bg-black/[0.06]">
          {reduce ? (
            <span className="block h-full w-3/5 rounded bg-accent/70" />
          ) : (
            <span className="block h-full w-2/5 rounded bg-accent animate-[gt-indet_1.35s_ease-in-out_infinite]" />
          )}
        </div>
      </div>
    )
  }

  const firstAt = Math.min(...phases.map((p) => p.at))
  const doneAts = phases.filter((p) => p.state === 'done').map((p) => p.at)
  const overallMs = (allDone && doneAts.length ? Math.max(...doneAts) : now) - firstAt
  const doneCount = steps.filter((s) => stateOf(s.agent) === 'done').length
  const activeStep = steps.find((s) => stateOf(s.agent) === 'active')
  const contentActive = stateOf('content') === 'active'
  const announce = allDone
    ? '生成が完了しました'
    : activeStep
      ? `${activeStep.activeLabel}中`
      : '生成を準備しています'

  return (
    <div className="w-full">
      <span className="sr-only" role="status" aria-live="polite">
        {announce}
      </span>

      <div className="mb-5 flex items-baseline justify-between">
        <div className="text-[13px] font-semibold text-ink-text">
          生成パイプライン
          <span className="ml-2 font-sans-latin text-[11px] font-semibold tabular-nums text-ink-muted">
            {doneCount} / {steps.length}
          </span>
        </div>
        <div className="font-sans-latin text-xs tabular-nums text-ink-muted" aria-hidden="true">
          {fmtSeconds(overallMs)}
        </div>
      </div>

      <div className="flex flex-col gap-5">
        {steps.map((step, i) => {
          const st = stateOf(step.agent)
          const doneEvent = eventOf(step.agent, 'done')
          const activeEvent = eventOf(step.agent, 'active')
          const perStep = doneEvent && activeEvent ? fmtSeconds(doneEvent.at - activeEvent.at) : null
          const last = i === steps.length - 1

          return (
            <div key={step.agent} className="relative grid grid-cols-[20px_1fr_auto] gap-3.5">
              {!last && (
                <span
                  className={`absolute left-[9px] top-6 bottom-[-20px] w-0.5 rounded ${
                    st === 'pending' ? 'bg-app-line' : 'bg-accent'
                  }`}
                />
              )}

              <div className="relative mt-0.5 grid h-5 w-5 place-items-center">
                {st === 'done' && (
                  <span className="grid h-5 w-5 place-items-center rounded-full bg-accent text-white">
                    <Check size={12} strokeWidth={3} />
                  </span>
                )}
                {st === 'active' && (
                  <span className="relative grid h-5 w-5 place-items-center rounded-full bg-accent-soft">
                    <span className="h-1.5 w-1.5 rounded-full bg-accent" />
                    {!reduce && (
                      <span className="absolute -inset-px animate-spin rounded-full border-2 border-transparent border-t-accent" />
                    )}
                  </span>
                )}
                {st === 'pending' && <span className="h-5 w-5 rounded-full ring-2 ring-inset ring-app-line" />}
              </div>

              <div className={st === 'pending' ? 'min-w-0 opacity-60' : 'min-w-0'}>
                <div
                  className={`flex items-center font-sans-latin text-[10px] font-bold uppercase tracking-[0.09em] ${
                    st === 'active' ? 'text-accent' : 'text-ink-muted'
                  }`}
                >
                  {step.role}
                  {step.det && (
                    <span className="ml-2 rounded-full border border-app-line px-1.5 py-px text-[9px] font-semibold normal-case tracking-normal text-ink-muted">
                      決定論
                    </span>
                  )}
                </div>
                <div
                  className={`mt-1 text-sm ${
                    st === 'pending' ? 'font-normal text-ink-muted' : 'font-medium text-ink-text'
                  }`}
                >
                  {st === 'active' ? `${step.activeLabel}…` : step.doneLabel}
                </div>

                {step.subs && st === 'active' && (
                  <ul className="mt-2.5 flex flex-col gap-1.5">
                    {step.subs.map((sub) => (
                      <li key={sub} className="flex items-center gap-2 text-xs text-ink-muted">
                        <span className="h-1 w-1 rounded-full bg-ink-muted/50" />
                        {sub}
                      </li>
                    ))}
                  </ul>
                )}

                {step.inputs && st !== 'pending' && (
                  <div className="mt-2.5 flex flex-wrap items-center gap-1.5">
                    <span className="rounded-full border border-app-line bg-black/[0.03] px-2 py-0.5 text-[11px] font-semibold text-accent">
                      参照
                    </span>
                    {step.inputs.map((chip) => (
                      <span
                        key={chip}
                        className="rounded-full border border-app-line bg-black/[0.03] px-2 py-0.5 text-[11px] text-ink-muted"
                      >
                        {chip}
                      </span>
                    ))}
                    {st === 'active' && (
                      <div className="mt-2 h-1 w-full basis-full overflow-hidden rounded bg-black/[0.06]">
                        {reduce ? (
                          <span className="block h-full w-3/5 rounded bg-accent/70" />
                        ) : (
                          <span className="block h-full w-2/5 rounded bg-accent animate-[gt-indet_1.35s_ease-in-out_infinite]" />
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>

              <div className="mt-0.5 text-right">
                {st === 'done' && (
                  <>
                    <div className="font-sans-latin text-xs font-medium tabular-nums text-ink-text">
                      {doneEvent ? metricText(step, doneEvent) : '完了'}
                    </div>
                    {perStep && (
                      <div className="mt-0.5 font-sans-latin text-[10.5px] tabular-nums text-ink-muted" aria-hidden="true">
                        {perStep}
                      </div>
                    )}
                  </>
                )}
                {st === 'active' && <span className="text-[11px] text-accent">実行中</span>}
                {st === 'pending' && (
                  <span className="inline-block rounded-full border border-app-line px-2 py-0.5 text-[11px] text-ink-muted">
                    待機中
                  </span>
                )}
              </div>
            </div>
          )
        })}
      </div>

      <div className="mt-5 border-t border-dashed border-app-line pt-3.5 text-xs leading-relaxed text-ink-muted/80">
        {contentActive
          ? '執筆エージェントが本文を生成中。完了するとこの表示は消え、本文に切り替わります。'
          : '根拠を収集中。完了するとこの表示は消え、本文に切り替わります。'}
      </div>
    </div>
  )
}
