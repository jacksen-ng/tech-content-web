'use client'

import type { ComponentPropsWithoutRef } from 'react'
import ReactMarkdown, { type Components } from 'react-markdown'
import remarkGfm from 'remark-gfm'

const remarkPlugins = [remarkGfm]

const components: Components = {
  table: ({ node, ...props }: ComponentPropsWithoutRef<'table'> & { node?: unknown }) => {
    void node
    return (
      <div className="markdown-table-wrap">
        <table {...props} />
      </div>
    )
  },
}

interface ArticleMarkdownProps {
  children: string
}

export function ArticleMarkdown({ children }: ArticleMarkdownProps) {
  return (
    <ReactMarkdown remarkPlugins={remarkPlugins} components={components}>
      {children}
    </ReactMarkdown>
  )
}
