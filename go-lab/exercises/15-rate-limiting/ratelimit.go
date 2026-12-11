// Package ratelimit drills a classic backend building block: a concurrency-safe
// token-bucket rate limiter, plus the HTTP middleware that returns 429 when a
// caller exceeds their rate.
package ratelimit

import (
	"sync"
	"time"
)

// NOTE: Middleware needs the "net/http" import. Add it when you get there.

// TokenBucket is a thread-safe token-bucket limiter. It holds up to `capacity`
// tokens and refills at `ratePerSec` tokens per second. Each allowed request
// consumes one token.
//
// The `now` field lets tests inject a fake clock; production code uses time.Now.
type TokenBucket struct {
	mu         sync.Mutex
	tokens     float64
	capacity   float64
	ratePerSec float64
	last       time.Time
	now        func() time.Time
}

// NewTokenBucket returns a bucket that starts FULL (capacity tokens), refilling
// at ratePerSec tokens per second.
//
// TODO: declare and implement NewTokenBucket — params
// (capacity int, ratePerSec float64), returns *TokenBucket. Note capacity
// arrives as an int but the field is a float64, so you must convert.

// refill adds tokens for the time elapsed since `last`, capped at capacity.
// Callers must hold b.mu. Implement this helper first — Allow uses it.
//
// TODO: declare and implement refill — pointer receiver `b *TokenBucket`, no
// params, no results. Lower-case name = unexported = package-private; the
// tests call it, which they can because they live in this same package.

// Allow reports whether one request may proceed right now. If a token is
// available it consumes one and returns true; otherwise it returns false.
// It must be safe to call from many goroutines at once.
//
// TODO: declare and implement Allow — pointer receiver `b *TokenBucket`, no
// params, returns bool.

// Middleware wraps next so that requests exceeding the limiter get status 429
// with body "rate limited"; allowed requests pass through.
//
// TODO: declare and implement Middleware — params
// (b *TokenBucket, next http.Handler), returns http.Handler.
