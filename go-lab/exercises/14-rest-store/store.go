// Package store drills the repository pattern: a concurrency-safe in-memory
// data store fronted by a REST/JSON HTTP API. This is the shape of a real
// service's persistence + transport layers, minus a database.
package store

import "sync"

// NOTE: NewRouter needs "net/http" and "encoding/json" (plus "strconv" for
// parsing the {id} wildcard), and List needs "sort". Add those imports as you
// get to them.

// Task is a single to-do item.
type Task struct {
	ID    int    `json:"id"`
	Title string `json:"title"`
	Done  bool   `json:"done"`
}

// Store is an in-memory, concurrency-safe repository of Tasks. IDs start at 1
// and increase. Protect every access with the mutex.
type Store struct {
	mu     sync.RWMutex
	tasks  map[int]Task
	nextID int
}

// NewStore returns a ready-to-use Store. (Remember: a nil map panics on write,
// so initialize the map here.)
//
// TODO: declare and implement NewStore — no params, returns *Store. A
// constructor returning a pointer, named New<Type>, is the Go convention.

// Create inserts a new task with the given title (Done=false), assigns it the
// next ID, and returns the stored task.
//
// TODO: declare and implement Create — pointer receiver `s *Store`, one string
// param title, returns Task.

// Get returns the task with id, and whether it existed. Use an RLock (read).
//
// TODO: declare and implement Get — pointer receiver `s *Store`, one int param
// id, returns (Task, bool) — the comma-ok shape.

// List returns all tasks sorted by ascending ID.
//
// TODO: declare and implement List — pointer receiver `s *Store`, no params,
// returns []Task.

// Delete removes the task with id and reports whether it existed.
//
// TODO: declare and implement Delete — pointer receiver `s *Store`, one int
// param id, returns bool.

// NewRouter builds the REST API over s and returns it as an http.Handler:
//
//	POST   /tasks        body {"title": "..."} -> 201 + created task JSON
//	GET    /tasks                              -> 200 + JSON array
//	GET    /tasks/{id}                         -> 200 + task JSON, or 404
//	DELETE /tasks/{id}                         -> 204, or 404
//
// Malformed IDs or bodies should return 400.
//
// TODO: declare and implement NewRouter — one *Store param s, returns
// http.Handler. It takes the store as a plain param rather than hanging off
// it as a method: transport depends on storage, not the reverse.
