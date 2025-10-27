import { test, expect } from '@playwright/test'

test.describe('Authentication Flow', () => {
  test('should display landing page with 3D hero', async ({ page }) => {
    await page.goto('/')
    
    await expect(page.locator('h1')).toContainText('Land your next job')
    await expect(page.locator('h1')).toContainText('10x faster')
    
    const canvas = page.locator('canvas')
    await expect(canvas).toBeVisible()
  })

  test('should navigate to registration page', async ({ page }) => {
    await page.goto('/')
    
    await page.click('text=Create account')
    await expect(page).toHaveURL('/register')
    
    await expect(page.locator('h1, h2')).toContainText(/sign up|create account/i)
  })

  test('should show validation errors on empty login', async ({ page }) => {
    await page.goto('/')
    
    await page.click('a[href="#signin"]')
    await page.waitForSelector('form')
    
    const submitButton = page.locator('button[type="submit"]').first()
    await submitButton.click()
    
    const errorMessage = page.locator('text=/required|invalid/i')
    await expect(errorMessage).toBeVisible({ timeout: 5000 })
  })

  test('should attempt login with credentials', async ({ page }) => {
    await page.goto('/')
    
    await page.click('a[href="#signin"]')
    await page.waitForSelector('input[type="email"]')
    
    await page.fill('input[type="email"]', 'test@example.com')
    await page.fill('input[type="password"]', 'password123')
    
    await page.click('button[type="submit"]')
    
    await page.waitForTimeout(1000)
  })
})

test.describe('Landing Page Features', () => {
  test('should display all feature sections', async ({ page }) => {
    await page.goto('/')
    
    await expect(page.locator('text=Smart Matching')).toBeVisible()
    await expect(page.locator('text=Auto-Apply')).toBeVisible()
    await expect(page.locator('text=Resume Tailoring')).toBeVisible()
  })

  test('should display pricing section', async ({ page }) => {
    await page.goto('/')
    
    await page.click('a[href="#pricing"]')
    
    await expect(page.locator('text=Starter')).toBeVisible()
    await expect(page.locator('text=Pro')).toBeVisible()
  })

  test('should have working navigation links', async ({ page }) => {
    await page.goto('/')
    
    const featuresLink = page.locator('a[href="#features"]')
    await expect(featuresLink).toBeVisible()
    
    await featuresLink.click()
    await page.waitForTimeout(500)
  })
})
