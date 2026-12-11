// Package middleware drills the classic net/http middleware pattern:
// functions that wrap an http.Handler to add cross-cutting behavior
// (auth, logging, panic recovery) and compose into a chain.
package middleware

import "net/http"

// Middleware wraps a handler, returning a new handler. This
// func(http.Handler) http.Handler shape is the Go convention.
type Middleware func(http.Handler) http.Handler

// Chain applies middlewares to h so that the FIRST middleware in the list is
// the OUTERMOST (runs first on the way in, last on the way out).
//
//	Chain(h, A, B) behaves like A(B(h)).
//
// TODO: declare and implement Chain — params (h http.Handler, mws ...Middleware),
// returns http.Handler. Note a variadic param must come last.

// RequireAuth returns a Middleware that rejects requests whose "Authorization"
// header is not exactly "Bearer secret" with status 401 and body "unauthorized".
// Authorized requests are passed through to next.
//
// TODO: declare and implement RequireAuth — one http.Handler param next,
// returns http.Handler. Its body returns http.HandlerFunc(func(w, r) {...}),
// the adapter that turns a func into a Handler.

// Recover returns a Middleware that recovers from any panic in next, writing
// status 500 and body "internal error" instead of crashing the server.
//
// TODO: declare and implement Recover — one http.Handler param next, returns
// http.Handler.

// Count returns a Middleware that increments *hits once per request (before
// calling next). It is used to prove the chain actually runs the wrapped
// handler. (Tests call it single-threaded, so no locking is required.)
//
// TODO: declare and implement Count — one *int param hits, returns Middleware
// (the named type, not the expanded func signature — compare it with
// RequireAuth above, which has the shape of a Middleware rather than
// returning one).
