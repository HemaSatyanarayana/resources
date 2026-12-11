// Package httpsvc drills net/http: handlers, ServeMux routing (Go 1.22+
// method+wildcard patterns), query params, and JSON responses.
package httpsvc

// NOTE: every declaration below needs "net/http", and ItemHandler also needs
// "encoding/json". Add those imports yourself — the handler signature is the
// thing worth memorizing here, so type it out from scratch each time.
//
// The handler signature, for reference, is the one net/http calls back into:
// two params, (w http.ResponseWriter, r *http.Request), and no results. Note
// that ResponseWriter is an interface (no star) while *http.Request is a
// pointer.

// HealthHandler writes status 200 and the plain-text body "ok".
//
// TODO: declare and implement HealthHandler as a handler func.

// GreetHandler reads the "name" query parameter and writes "Hello, <name>!".
// If "name" is absent or empty, use "World". Always status 200, plain text.
//
// TODO: declare and implement GreetHandler as a handler func.

// Item is the JSON payload returned by ItemHandler.
type Item struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Price int    `json:"price_cents"`
}

// ItemHandler responds with an Item encoded as JSON. It must:
//   - set the "Content-Type" header to "application/json"
//   - encode this exact item: {ID: 7, Name: "widget", Price: 500}
//   - default status is 200 (no need to call WriteHeader)
//
// TODO: declare and implement ItemHandler as a handler func.

// NewRouter wires the handlers onto an *http.ServeMux using Go 1.22+ method
// patterns and returns it as an http.Handler:
//
//	GET /health        -> HealthHandler
//	GET /greet         -> GreetHandler
//	GET /items/{id}    -> EchoIDHandler (see below)
//	GET /item          -> ItemHandler
//
// TODO: declare and implement NewRouter — no params, returns http.Handler.
// Returning the interface rather than *http.ServeMux is the idiom here.

// EchoIDHandler reads the {id} path wildcard (r.PathValue("id")) and writes
// "item <id>" as plain text, e.g. "item 42".
//
// TODO: declare and implement EchoIDHandler as a handler func.
