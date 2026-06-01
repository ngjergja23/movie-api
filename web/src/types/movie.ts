export interface Movie {
  id: number
  title: string
  director: string
  year: number
}

export interface MovieCreate {
  title: string
  director: string
  year: number
}

// (sva polja opcionalna ?)
export interface MovieAzuriranje {
  title?: string
  director?: string
  year?: number
}
