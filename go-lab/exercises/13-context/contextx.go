// Package contextx drills context.Context: cancellation, deadlines, and
// request-scoped values — the backbone of well-behaved Go servers.
package contextx

// NOTE: you will need the "context" and "time" imports. Add them as you
// declare each function — by convention ctx context.Context is always the
// FIRST parameter.

// SumWithContext adds up nums, simulating perItem of work before counting each
// one. Between items it must respect ctx: if ctx is cancelled or its deadline
// passes, stop immediately and return the sum-so-far plus ctx.Err().
// If it finishes all items, return the full sum and nil.
//
// Use a select over <-ctx.Done() and <-time.After(perItem).
//
// TODO: declare and implement SumWithContext — params
// (ctx context.Context, nums []int, perItem time.Duration), returns
// (int, error).

// ctxKey is an UNEXPORTED type used for context value keys. Using a private
// type prevents key collisions with other packages — never use a bare string.
type ctxKey int

const requestIDKey ctxKey = 0

// WithRequestID returns a copy of ctx carrying the given request id.
//
// TODO: declare and implement WithRequestID — params
// (ctx context.Context, id string), returns context.Context.

// RequestID extracts the request id previously stored with WithRequestID.
// If none is present, it returns ("", false).
//
// TODO: declare and implement RequestID — one context.Context param ctx,
// returns (string, bool).

// Race runs work in a goroutine and returns whichever happens first:
//   - work finishes -> (its result, nil)
//   - ctx is done   -> (0, ctx.Err())
//
// Use a result channel and a select. (The goroutine may keep running after a
// ctx cancellation; that's acceptable for this exercise — make the channel
// buffered so the goroutine never blocks forever.)
//
// TODO: declare and implement Race — params
// (ctx context.Context, work func() int), returns (int, error). Note the
// func-typed parameter: `work func() int` is a param named work whose type is
// "func taking nothing, returning int".
