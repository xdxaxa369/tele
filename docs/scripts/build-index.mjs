import { readdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs'
import { crc32, deflateRawSync } from 'node:zlib'

const root = new URL('./', import.meta.url)
const raw = 'https://raw.githubusercontent.com/gettele/desktop/main/docs/scripts'
const tree = 'https://github.com/gettele/desktop/tree/main/docs/scripts'
const entryFiles = ['index.ts', 'index.js']
const textFile = /\.(ts|mts|js|mjs|json|md|txt|svg|css|html)$/i
const fields = ['name', 'description', 'author', 'icon', 'version', 'homepage']
const required = ['name', 'description', 'author', 'version']
const literal = String.raw`'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"`
const decode = (token) => Function(`return ${token}`)()

const filesOf = (folder, prefix = '') => readdirSync(folder, { withFileTypes: true })
  .filter((dirent) => !dirent.name.startsWith('.'))
  .sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0))
  .flatMap((dirent) => dirent.isDirectory()
    ? filesOf(new URL(`${dirent.name}/`, folder), `${prefix}${dirent.name}/`)
    : [{ name: `${prefix}${dirent.name}`, url: new URL(dirent.name, folder) }])

const zip = (files) => {
  const locals = []
  const centrals = []
  let offset = 0
  for (const { name, data } of files) {
    const path = Buffer.from(name, 'utf8')
    const packed = deflateRawSync(data, { level: 9 })
    const header = (size, signature) => {
      const buffer = Buffer.alloc(size)
      buffer.writeUInt32LE(signature, 0)
      return buffer
    }
    const local = header(30, 0x04034b50)
    local.writeUInt16LE(20, 4)
    local.writeUInt16LE(0x0800, 6)
    local.writeUInt16LE(8, 8)
    local.writeUInt16LE(0x21, 12)
    local.writeUInt32LE(crc32(data), 14)
    local.writeUInt32LE(packed.length, 18)
    local.writeUInt32LE(data.length, 22)
    local.writeUInt16LE(path.length, 26)
    const central = header(46, 0x02014b50)
    central.writeUInt16LE(20, 4)
    central.writeUInt16LE(20, 6)
    central.writeUInt16LE(0x0800, 8)
    central.writeUInt16LE(8, 10)
    central.writeUInt16LE(0x21, 14)
    central.writeUInt32LE(crc32(data), 16)
    central.writeUInt32LE(packed.length, 20)
    central.writeUInt32LE(data.length, 24)
    central.writeUInt16LE(path.length, 28)
    central.writeUInt32LE(offset, 42)
    locals.push(local, path, packed)
    centrals.push(central, path)
    offset += local.length + path.length + packed.length
  }
  const directory = Buffer.concat(centrals)
  const end = Buffer.alloc(22)
  end.writeUInt32LE(0x06054b50, 0)
  end.writeUInt16LE(files.length, 8)
  end.writeUInt16LE(files.length, 10)
  end.writeUInt32LE(directory.length, 12)
  end.writeUInt32LE(offset, 16)
  return Buffer.concat([...locals, directory, end])
}

const pack = (id) => {
  const files = filesOf(new URL(`${id}/`, root)).map(({ name, url }) => {
    const data = readFileSync(url)
    return {
      name: `${id}/${name}`,
      data: textFile.test(name) ? Buffer.from(data.toString('utf8').replace(/\r\n/g, '\n'), 'utf8') : data,
    }
  })
  writeFileSync(new URL(`${id}.zip`, root), zip(files))
}

const peek = (id, source) => {
  const start = source.indexOf('defineScript({')
  if (start < 0) throw new Error(`${id}: no defineScript({ ... })`)
  const end = source.indexOf('\n  setup(', start)
  const head = source.slice(start, end < 0 ? undefined : end)
  const meta = {}
  for (const field of fields) {
    const match = head.match(new RegExp(String.raw`\n  ${field}: (${literal}),`))
    if (match) meta[field] = decode(match[1])
  }
  for (const field of required) {
    if (!meta[field]) throw new Error(`${id}: defineScript has no ${field}`)
  }
  const grants = head.match(/\n  grants: \[([^\]]*)\]/)
  const { name, description, author, icon, version, homepage } = meta
  return {
    id,
    name,
    description,
    author,
    icon,
    grants: grants ? [...grants[1].matchAll(new RegExp(literal, 'g'))].map((m) => decode(m[0])) : [],
    version,
    homepage,
  }
}

const entries = readdirSync(root, { withFileTypes: true })
  .filter((dirent) => dirent.isDirectory())
  .map((dirent) => dirent.name)
  .sort()
  .map((id) => {
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(id)) throw new Error(`${id}: an id is lowercase words joined by -`)
    const single = new URL(`${id}/script.ts`, root)
    const entry = entryFiles.find((name) => existsSync(new URL(`${id}/${name}`, root)))
    if (!existsSync(single) && !entry) throw new Error(`${id}: no script.ts, index.ts or index.js`)
    const file = existsSync(single) ? single : new URL(`${id}/${entry}`, root)
    const meta = peek(id, readFileSync(file, 'utf8').replace(/\r\n/g, '\n'))
    if (existsSync(single)) return { ...meta, source: `${raw}/${id}/script.ts` }
    pack(id)
    return { ...meta, source: `${tree}/${id}`, package: `${raw}/${id}.zip` }
  })

writeFileSync(new URL('index.json', root), JSON.stringify(entries, null, 2) + '\n')
console.log(`index.json: ${entries.length} scripts`)
