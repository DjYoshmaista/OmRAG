import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Spinner } from '../src/components/spinner';

describe('@omrag/ui - Spinner', () => {
  it('should render spinner', () => {
    const { container } = render(<Spinner />);
    const spinner = container.querySelector('.animate-spin');
    expect(spinner).toBeInTheDocument();
  });

  it('should render default size', () => {
    const { container } = render(<Spinner />);
    // Spinner has a wrapper div, the actual spinner is the second child
    const spinner = container.querySelector('.animate-spin') as HTMLElement;
    expect(spinner).toHaveClass('h-8');
    expect(spinner).toHaveClass('w-8');
  });

  it('should render small size', () => {
    const { container } = render(<Spinner size="sm" />);
    const spinner = container.querySelector('.animate-spin') as HTMLElement;
    expect(spinner).toHaveClass('h-4');
    expect(spinner).toHaveClass('w-4');
  });

  it('should render large size', () => {
    const { container } = render(<Spinner size="lg" />);
    const spinner = container.querySelector('.animate-spin') as HTMLElement;
    expect(spinner).toHaveClass('h-12');
    expect(spinner).toHaveClass('w-12');
  });

  it('should render default variant', () => {
    const { container } = render(<Spinner />);
    const spinner = container.querySelector('.animate-spin') as HTMLElement;
    expect(spinner).toHaveClass('text-blue-600');
  });

  it('should render white variant', () => {
    const { container } = render(<Spinner variant="white" />);
    const spinner = container.querySelector('.animate-spin') as HTMLElement;
    expect(spinner).toHaveClass('text-white');
  });

  it('should render gray variant', () => {
    const { container } = render(<Spinner variant="gray" />);
    const spinner = container.querySelector('.animate-spin') as HTMLElement;
    expect(spinner).toHaveClass('text-gray-600');
  });

  it('should apply custom className to spinner element', () => {
    const { container } = render(<Spinner className="custom-spinner" />);
    const spinner = container.querySelector('.animate-spin') as HTMLElement;
    expect(spinner).toHaveClass('custom-spinner');
  });

  it('should have loading role for accessibility', () => {
    render(<Spinner />);
    expect(screen.getByRole('status')).toBeInTheDocument();
  });

  it('should have screen reader text', () => {
    render(<Spinner />);
    expect(screen.getByText('Loading...')).toBeInTheDocument();
    expect(screen.getByText('Loading...')).toHaveClass('sr-only');
  });
});
