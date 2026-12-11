// Package configjson drills encoding/json (struct tags, marshal/unmarshal,
// custom marshaling) and the sort package.
package configjson

// NOTE: you will need "encoding/json", "sort", and "fmt" (for formatting the
// hex color). Add each import as you reach for it.

// User models a JSON object. Fill in the STRUCT TAGS so it (un)marshals as:
//
//	{"name":"Ada","age":36,"email":"ada@x.io","is_admin":true}
//
// Requirements:
//   - Name  -> "name"
//   - Age   -> "age"
//   - Email -> "email", but OMITTED when empty (omitempty)
//   - Admin -> "is_admin"
type User struct {
	Name  string // TODO: add `json:"name"`
	Age   int    // TODO: add `json:"age"`
	Email string // TODO: add `json:"email,omitempty"`
	Admin bool   // TODO: add `json:"is_admin"`
}

// ParseUser decodes JSON bytes into a User. Return the error from json.Unmarshal.
//
// TODO: declare and implement ParseUser — one []byte param data, returns
// (User, error).

// ToJSON encodes u as JSON bytes. Return the error from json.Marshal.
//
// TODO: declare and implement ToJSON — one User param u, returns
// ([]byte, error).

// SortByAge sorts users in place, ascending by Age, breaking ties by Name
// (ascending). Use sort.Slice.
//
// TODO: declare and implement SortByAge — one []User param users, no results
// (it sorts in place).

// HexColor is a 24-bit RGB color. Implement json.Marshaler so it encodes as a
// JSON string like "#ff8800" (lower-case, always 6 hex digits).
type HexColor uint32

// MarshalJSON makes HexColor a json.Marshaler.
// Hint: the returned bytes must include the surrounding quotes, e.g. []byte(`"#ff8800"`).
//
// TODO: declare and implement MarshalJSON — value receiver `c HexColor`, no
// params, returns ([]byte, error). The name and signature must match
// json.Marshaler exactly or encoding/json will ignore it.
