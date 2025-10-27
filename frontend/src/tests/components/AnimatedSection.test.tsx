import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import AnimatedSection from '../../components/AnimatedSection'

describe('AnimatedSection', () => {
  it('renders children correctly', () => {
    render(
      <AnimatedSection>
        <div>Test Content</div>
      </AnimatedSection>
    )
    
    expect(screen.getByText('Test Content')).toBeInTheDocument()
  })

  it('applies custom className', () => {
    const { container } = render(
      <AnimatedSection className="custom-class">
        <div>Test</div>
      </AnimatedSection>
    )
    
    expect(container.firstChild).toHaveClass('custom-class')
  })
})
